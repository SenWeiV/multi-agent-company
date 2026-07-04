"""Cancellation token and active-run registry for phase discussions.

Allows /reset and /end commands to signal running phase discussions to stop,
preventing further LLM API calls and saving tokens.
"""

from __future__ import annotations

import logging
import threading
from datetime import UTC, datetime

logger = logging.getLogger(__name__)


class CancellationToken:
    """Thread-safe cancellation signal for a running phase discussion."""

    def __init__(self, thread_id: str, runtrace_ref: str | None = None) -> None:
        self._event = threading.Event()
        self.thread_id = thread_id
        self.runtrace_ref = runtrace_ref
        self.created_at = datetime.now(UTC)
        self.cancelled_at: datetime | None = None
        self.cancel_reason: str | None = None

    @property
    def is_cancelled(self) -> bool:
        return self._event.is_set()

    def cancel(self, reason: str = "user_command") -> None:
        if not self._event.is_set():
            self._event.set()
            self.cancelled_at = datetime.now(UTC)
            self.cancel_reason = reason
            logger.info(
                "CancellationToken fired for thread=%s reason=%s",
                self.thread_id, reason,
            )


class ActiveRunRegistry:
    """Global registry of active phase discussion runs, keyed by thread_id.

    Thread-safe. Used to:
    1. Check if a thread has an active phase discussion (for opinion injection)
    2. Cancel a running discussion when /reset or /end is received
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._tokens: dict[str, CancellationToken] = {}

    def register(self, thread_id: str, runtrace_ref: str | None = None) -> CancellationToken:
        token = CancellationToken(thread_id, runtrace_ref)
        with self._lock:
            existing = self._tokens.get(thread_id)
            if existing and not existing.is_cancelled:
                existing.cancel("superseded_by_new_run")
            self._tokens[thread_id] = token
        logger.info("ActiveRunRegistry: registered token for thread=%s", thread_id)
        return token

    def cancel(self, thread_id: str, reason: str = "user_command") -> bool:
        """Cancel the active run for a thread. Returns True if a token was found and cancelled."""
        with self._lock:
            token = self._tokens.get(thread_id)
        if token is None:
            return False
        token.cancel(reason)
        return True

    def is_active(self, thread_id: str) -> bool:
        """Check if a thread has an active (non-cancelled) phase discussion."""
        with self._lock:
            token = self._tokens.get(thread_id)
        return token is not None and not token.is_cancelled

    def unregister(self, thread_id: str) -> None:
        with self._lock:
            self._tokens.pop(thread_id, None)

    def get_token(self, thread_id: str) -> CancellationToken | None:
        with self._lock:
            return self._tokens.get(thread_id)


_active_run_registry = ActiveRunRegistry()


def get_active_run_registry() -> ActiveRunRegistry:
    return _active_run_registry
