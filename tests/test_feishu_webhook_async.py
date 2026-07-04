from __future__ import annotations

import time
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.feishu.models import FeishuWebhookResult
from app.main import app

client = TestClient(app)


def _event_payload() -> dict:
    suffix = uuid4().hex[:8]
    return {
        "schema": "2.0",
        "header": {
            "event_type": "im.message.receive_v1",
            "app_id": "cli-async-test",
            "event_id": f"evt-async-{suffix}",
        },
        "event": {
            "sender": {"sender_id": {"open_id": "ou-user-async"}},
            "message": {
                "message_id": f"om-async-{suffix}",
                "message_type": "text",
                "chat_type": "p2p",
                "chat_id": f"oc_dm_async_{suffix}",
                "content": "{\"text\":\"async path\"}",
            },
        },
    }


def _settings(async_enabled: bool) -> Settings:
    s = Settings()
    object.__setattr__(s, "feishu_webhook_async_enabled", async_enabled)
    return s


def test_url_verification_returns_challenge_synchronously_in_async_mode() -> None:
    with patch("app.api.routes.feishu.get_settings", return_value=_settings(True)):
        response = client.post(
            "/api/v1/feishu/events",
            json={"type": "url_verification", "challenge": "chal-async"},
        )
    assert response.status_code == 200
    assert response.json() == {"challenge": "chal-async"}


def test_async_mode_acks_immediately_and_schedules_background() -> None:
    processed: list[bytes] = []

    def _slow_handle(raw_body: bytes, headers: dict) -> FeishuWebhookResult:
        # Simulate a long phase discussion; the response must not wait on this.
        time.sleep(0.3)
        processed.append(raw_body)
        return FeishuWebhookResult(status="processed")

    with patch("app.api.routes.feishu.get_settings", return_value=_settings(True)):
        with patch(
            "app.feishu.services.get_feishu_surface_adapter_service"
        ) as mock_factory:
            mock_factory.return_value.handle_callback.side_effect = _slow_handle

            start = time.monotonic()
            response = client.post("/api/v1/feishu/events", json=_event_payload())
            elapsed = time.monotonic() - start

    assert response.status_code == 200
    assert response.json() == {"status": "accepted"}
    # The ack returned well before the 0.3s background work finished.
    assert elapsed < 0.2


def test_async_mode_background_exception_is_swallowed() -> None:
    from app.api.routes.feishu import _process_callback_in_background

    with patch("app.api.routes.feishu.get_feishu_surface_adapter_service") as mock_factory:
        mock_factory.return_value.handle_callback.side_effect = RuntimeError("boom")
        # Must not raise — background processing logs and swallows failures.
        _process_callback_in_background(b"{}", {})


def test_sync_mode_still_returns_full_result_body() -> None:
    # Default (async disabled) path must preserve the synchronous response body.
    with patch("app.api.routes.feishu.get_settings", return_value=_settings(False)):
        response = client.post(
            "/api/v1/feishu/events",
            json={"type": "url_verification", "challenge": "chal-sync"},
        )
    assert response.status_code == 200
    assert response.json() == {"challenge": "chal-sync"}
