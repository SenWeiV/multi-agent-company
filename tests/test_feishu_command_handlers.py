from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from app.conversation.models import ConversationSurface, ConversationThread
from app.feishu.commands import ParsedCommand, parse_feishu_command
from app.feishu.models import FeishuWebhookResult


class TestCommandHandlerEndCommand:
    """Test /end command handler logic in FeishuSurfaceAdapterService."""

    def _make_thread(self, status: str = "active", topic_id: str | None = None) -> ConversationThread:
        return ConversationThread(
            thread_id="thread-001",
            surface=ConversationSurface.FEISHU_GROUP,
            channel_id="feishu-group-oc_abc123",
            provider="feishu",
            title="Test thread",
            status=status,
            topic_id=topic_id,
            created_at=datetime.now(UTC),
        )

    def test_end_command_parsed_correctly(self):
        cmd = parse_feishu_command("/end")
        assert cmd is not None
        assert cmd.command == "end"

    def test_end_command_with_no_active_thread(self):
        from app.feishu.commands import parse_feishu_command
        cmd = parse_feishu_command("/end")
        assert cmd is not None
        assert cmd.command == "end"

    def test_status_command_parsed(self):
        cmd = parse_feishu_command("/status")
        assert cmd is not None
        assert cmd.command == "status"

    def test_reset_command_parsed(self):
        cmd = parse_feishu_command("/reset")
        assert cmd is not None
        assert cmd.command == "reset"


class TestTopicIdGeneration:
    """Test that topic IDs are generated correctly."""

    def test_topic_id_format(self):
        from app.feishu.commands import generate_topic_id
        topic_id = generate_topic_id()
        assert topic_id.startswith("t_")
        parts = topic_id.split("_")
        assert len(parts) == 3
        assert len(parts[1]) == 8  # date part: YYYYMMDD
        assert len(parts[2]) == 6  # random hex

    def test_topic_ids_are_unique(self):
        from app.feishu.commands import generate_topic_id
        ids = {generate_topic_id() for _ in range(100)}
        assert len(ids) == 100


class TestEndCancelsActiveDiscussion:
    """/end must cancel an active phase discussion (parity with /reset)."""

    def _make_thread(self, thread_id: str = "thread-end-01") -> ConversationThread:
        return ConversationThread(
            thread_id=thread_id,
            surface=ConversationSurface.FEISHU_GROUP,
            channel_id="feishu-group-oc_end",
            provider="feishu",
            title="Test thread",
            status="active",
            created_at=datetime.now(UTC),
        )

    def _make_service(self, thread: ConversationThread):
        from app.feishu.services import FeishuSurfaceAdapterService

        conversation = MagicMock()
        conversation.find_thread_by_surface_channel.return_value = thread
        conversation.end_thread.return_value = thread

        service = FeishuSurfaceAdapterService(
            inbound_store=MagicMock(),
            group_debug_store=MagicMock(),
            outbound_store=MagicMock(),
            conversation_service=conversation,
        )
        # send_text_message hits network/store; stub it out for the handler test.
        service.send_text_message = MagicMock(return_value=None)  # type: ignore[method-assign]
        return service, conversation

    def test_end_cancels_active_token_and_clears_opinions(self):
        from app.orchestration.cancellation import get_active_run_registry
        from app.orchestration.opinion_queue import get_opinion_queue

        thread = self._make_thread()
        registry = get_active_run_registry()
        opinion_queue = get_opinion_queue()
        registry.unregister(thread.thread_id)  # clean slate

        token = registry.register(thread.thread_id)
        opinion_queue.push(thread.thread_id, "engineering-lead", "记得考虑并发")
        assert registry.is_active(thread.thread_id) is True
        assert opinion_queue.has_pending(thread.thread_id) is True

        service, conversation = self._make_service(thread)
        binding = MagicMock()
        binding.virtual_employee = "chief-of-staff"

        result = service._handle_end_command(
            app_id="app-1",
            chat_id="oc_end",
            surface=ConversationSurface.FEISHU_GROUP,
            channel_id="feishu-group-oc_end",
            binding=binding,
            event={},
            source_message_id="msg-end-1",
        )

        assert isinstance(result, FeishuWebhookResult)
        assert token.is_cancelled is True
        assert token.cancel_reason == "end_command"
        assert opinion_queue.has_pending(thread.thread_id) is False
        conversation.end_thread.assert_called_once_with(thread.thread_id)

        registry.unregister(thread.thread_id)

    def test_end_without_active_run_is_noop_but_still_ends(self):
        from app.orchestration.cancellation import get_active_run_registry

        thread = self._make_thread(thread_id="thread-end-02")
        registry = get_active_run_registry()
        registry.unregister(thread.thread_id)
        assert registry.is_active(thread.thread_id) is False

        service, conversation = self._make_service(thread)
        binding = MagicMock()
        binding.virtual_employee = "chief-of-staff"

        result = service._handle_end_command(
            app_id="app-1",
            chat_id="oc_end",
            surface=ConversationSurface.FEISHU_GROUP,
            channel_id="feishu-group-oc_end",
            binding=binding,
            event={},
            source_message_id="msg-end-2",
        )

        # No active token: cancel is a no-op, but the thread is still ended.
        assert isinstance(result, FeishuWebhookResult)
        conversation.end_thread.assert_called_once_with(thread.thread_id)
