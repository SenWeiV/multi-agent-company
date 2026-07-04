from __future__ import annotations

import pytest

from app.orchestration.cancellation import (
    ActiveRunRegistry,
    CancellationToken,
)


class TestCancellationToken:
    def test_new_token_not_cancelled(self) -> None:
        tok = CancellationToken("thread-1")
        assert tok.is_cancelled is False
        assert tok.cancel_reason is None
        assert tok.cancelled_at is None

    def test_cancel_sets_state(self) -> None:
        tok = CancellationToken("thread-1")
        tok.cancel("reset_command")
        assert tok.is_cancelled is True
        assert tok.cancel_reason == "reset_command"
        assert tok.cancelled_at is not None

    def test_cancel_is_idempotent_keeps_first_reason(self) -> None:
        tok = CancellationToken("thread-1")
        tok.cancel("first")
        tok.cancel("second")
        assert tok.cancel_reason == "first"


class TestActiveRunRegistry:
    def test_register_marks_active(self) -> None:
        reg = ActiveRunRegistry()
        reg.register("thread-1")
        assert reg.is_active("thread-1") is True

    def test_unregister_removes_token(self) -> None:
        reg = ActiveRunRegistry()
        reg.register("thread-1")
        reg.unregister("thread-1")
        assert reg.is_active("thread-1") is False
        assert reg.get_token("thread-1") is None

    def test_unregister_missing_is_noop(self) -> None:
        reg = ActiveRunRegistry()
        # Should not raise even if never registered.
        reg.unregister("ghost-thread")
        assert reg.is_active("ghost-thread") is False

    def test_cancel_returns_true_when_present(self) -> None:
        reg = ActiveRunRegistry()
        reg.register("thread-1")
        assert reg.cancel("thread-1", reason="end_command") is True
        assert reg.is_active("thread-1") is False
        tok = reg.get_token("thread-1")
        assert tok is not None and tok.cancel_reason == "end_command"

    def test_cancel_returns_false_when_absent(self) -> None:
        reg = ActiveRunRegistry()
        assert reg.cancel("nope") is False

    def test_supersede_cancels_prior_token(self) -> None:
        reg = ActiveRunRegistry()
        first = reg.register("thread-1")
        second = reg.register("thread-1")
        assert first.is_cancelled is True
        assert first.cancel_reason == "superseded_by_new_run"
        assert second.is_cancelled is False
        assert reg.get_token("thread-1") is second

    def test_is_active_state_transitions(self) -> None:
        reg = ActiveRunRegistry()
        assert reg.is_active("t") is False  # before register
        tok = reg.register("t")
        assert reg.is_active("t") is True  # after register
        tok.cancel("reset_command")
        assert reg.is_active("t") is False  # cancelled but still registered
        reg.unregister("t")
        assert reg.is_active("t") is False  # after unregister


def _run_with_lifecycle(reg: ActiveRunRegistry, thread_id: str, body) -> object:
    """Mirror the production try/finally shape in services.py so the
    unregister contract is exercised without the full orchestration stack."""
    reg.register(thread_id)
    try:
        return body()
    finally:
        reg.unregister(thread_id)


class TestRunLifecycle:
    def test_token_unregistered_after_normal_completion(self) -> None:
        reg = ActiveRunRegistry()
        result = _run_with_lifecycle(reg, "thread-1", lambda: {"reply_count": 3})
        assert result == {"reply_count": 3}
        assert reg.is_active("thread-1") is False

    def test_token_unregistered_after_exception(self) -> None:
        reg = ActiveRunRegistry()

        def _boom():
            raise RuntimeError("orchestrator blew up")

        with pytest.raises(RuntimeError, match="blew up"):
            _run_with_lifecycle(reg, "thread-1", _boom)
        # finally must have cleaned up despite the exception.
        assert reg.is_active("thread-1") is False
        assert reg.get_token("thread-1") is None
