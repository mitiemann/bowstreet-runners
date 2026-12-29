"""The audit log: what dispatch was asked to do, and what came of it."""

import json
import os
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol


@dataclass(frozen=True)
class CallRecord:
    """Written before anything runs."""

    record_id: str
    """Created by dispatch, unique per call."""
    call_id: str
    """The model server's ID, to match against the transcript."""
    tool: str
    arguments: str
    """Raw, exactly as the model sent them."""
    refusal: str | None
    """None means the call was allowed."""


@dataclass(frozen=True)
class ResultRecord:
    """Written after an allowed call has run."""

    record_id: str
    """The same as in the call's ``CallRecord``."""
    exit_code: int | None
    """None if the executor raised."""
    output: str
    """The output, or the error the executor raised."""


class AuditLog(Protocol):
    """Where records go. There is deliberately no default."""

    async def record(self, entry: CallRecord | ResultRecord) -> None:
        """Store ``entry``, or raise if that is not possible."""
        ...


def _stamp(entry: CallRecord | ResultRecord, seq: int) -> dict[str, Any]:
    """The stored form: the log, not the caller, sets order and time."""
    return {
        "seq": seq,
        "time": datetime.now(UTC).isoformat(),
        "type": "call" if isinstance(entry, CallRecord) else "result",
        **asdict(entry),
    }


class MemoryAuditLog:
    """Keeps the records in a list, for tests and experiments."""

    def __init__(self) -> None:
        self.entries: list[dict[str, Any]] = []

    async def record(self, entry: CallRecord | ResultRecord) -> None:
        self.entries.append(_stamp(entry, len(self.entries)))


class JsonlAuditLog:
    """Appends one JSON object per line to a file.

    Numbering continues from the lines already there. It assumes a single
    writer. The file is not tamper-proof: whoever can write to it can change
    it.
    """

    def __init__(self, path: Path) -> None:
        self.path = path
        self._seq = len(path.read_bytes().splitlines()) if path.exists() else 0

    async def record(self, entry: CallRecord | ResultRecord) -> None:
        line = json.dumps(_stamp(entry, self._seq)) + "\n"
        # Readable by the owner only: command output may contain secrets.
        fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write(line)
        self._seq += 1
