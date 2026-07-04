from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

_KNOWN_COMMANDS = {"new", "end", "status", "reset", "inject"}

_AT_MENTION_RE = re.compile(r"@([\w-]+)")


@dataclass
class ParsedCommand:
    command: str
    argument: str = ""
    targets: list[str] = field(default_factory=list)


def parse_feishu_command(text: str) -> ParsedCommand | None:
    stripped = text.strip()
    if not stripped.startswith("/"):
        return None
    lowered = stripped.lower()
    for cmd in _KNOWN_COMMANDS:
        if lowered == f"/{cmd}":
            return ParsedCommand(command=cmd)
        if cmd == "new" and lowered.startswith("/new "):
            argument = stripped[5:].strip()
            return ParsedCommand(command="new", argument=argument)
        if cmd == "inject" and lowered.startswith("/inject "):
            raw_arg = stripped[8:].strip()
            targets = _AT_MENTION_RE.findall(raw_arg)
            body = _AT_MENTION_RE.sub("", raw_arg).strip()
            return ParsedCommand(command="inject", argument=body, targets=targets)
    return None


def generate_topic_id() -> str:
    date_part = datetime.now(UTC).strftime("%Y%m%d")
    random_part = uuid4().hex[:6]
    return f"t_{date_part}_{random_part}"
