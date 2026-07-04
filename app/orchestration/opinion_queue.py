"""In-memory opinion queue for user mid-discussion feedback.

When a user @ an agent during an active phase discussion, the opinion
is pushed here. The PhaseOrchestrator drains it each turn and injects
the opinion into the target agent's context.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class UserOpinion:
    target_agent_id: str
    text: str


class OpinionQueue:
    """Thread-safe opinion queue keyed by thread_id."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._queues: dict[str, list[UserOpinion]] = {}

    def push(self, thread_id: str, target_agent_id: str, text: str) -> None:
        with self._lock:
            if thread_id not in self._queues:
                self._queues[thread_id] = []
            self._queues[thread_id].append(UserOpinion(target_agent_id=target_agent_id, text=text))
        logger.info("OpinionQueue: pushed opinion for thread=%s target=%s", thread_id, target_agent_id)

    def drain(self, thread_id: str) -> list[tuple[str, str]]:
        """Drain all pending opinions for a thread. Returns list of (target_agent_id, text)."""
        with self._lock:
            opinions = self._queues.pop(thread_id, [])
        return [(o.target_agent_id, o.text) for o in opinions]

    def clear(self, thread_id: str) -> None:
        with self._lock:
            self._queues.pop(thread_id, None)

    def has_pending(self, thread_id: str) -> bool:
        with self._lock:
            return bool(self._queues.get(thread_id))


_opinion_queue = OpinionQueue()


def get_opinion_queue() -> OpinionQueue:
    return _opinion_queue
