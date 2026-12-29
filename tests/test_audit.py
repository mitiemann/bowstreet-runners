"""What dispatch records, and that nothing runs unrecorded."""

import json
from pathlib import Path

import pytest

from bowstreet.dispatch import ExecutionResult, ToolCall, dispatch
from bowstreet.telemetry import (
    CallRecord,
    JsonlAuditLog,
    MemoryAuditLog,
    ResultRecord,
)


class FakeExecutor:
    def __init__(self, error: BaseException | None = None) -> None:
        self.commands: list[str] = []
        self.error = error

    async def run(self, command: str) -> ExecutionResult:
        self.commands.append(command)
        if self.error:
            raise self.error
        return ExecutionResult(2, "out")


def _call(arguments: str = '{"command": "ls"}', name: str = "shell") -> ToolCall:
    return ToolCall.model_validate(
        {"id": "1", "function": {"name": name, "arguments": arguments}}
    )


async def test_allowed_call_is_recorded_with_its_result() -> None:
    audit = MemoryAuditLog()

    await dispatch(_call(), FakeExecutor(), audit)

    call, result = audit.entries
    assert (call["type"], call["call_id"], call["refusal"]) == ("call", "1", None)
    assert call["arguments"] == '{"command": "ls"}'
    assert (result["type"], result["exit_code"], result["output"]) == (
        "result",
        2,
        "out",
    )
    assert result["record_id"] == call["record_id"]
    assert [call["seq"], result["seq"]] == [0, 1]


async def test_record_ids_differ_when_the_server_repeats_its_id() -> None:
    audit = MemoryAuditLog()

    await dispatch(_call(), FakeExecutor(), audit)
    await dispatch(_call(), FakeExecutor(), audit)

    assert len({entry["record_id"] for entry in audit.entries}) == 2


@pytest.mark.parametrize(
    ("call", "refusal"),
    [
        (_call(name="sudo"), "unknown tool 'sudo'"),
        (_call("not json"), "bad arguments"),
    ],
)
async def test_refused_call_is_recorded(call: ToolCall, refusal: str) -> None:
    audit = MemoryAuditLog()

    await dispatch(call, FakeExecutor(), audit)

    (entry,) = audit.entries
    assert entry["refusal"] == refusal


@pytest.mark.parametrize("error", [OSError("boom"), KeyboardInterrupt()])
async def test_executor_exception_is_recorded_and_raised(
    error: BaseException,
) -> None:
    audit = MemoryAuditLog()

    with pytest.raises(type(error)):
        await dispatch(_call(), FakeExecutor(error), audit)

    assert audit.entries[-1]["exit_code"] is None
    assert audit.entries[-1]["output"] == repr(error)


async def test_nothing_runs_if_the_call_cannot_be_recorded() -> None:
    class BrokenLog:
        async def record(self, entry: CallRecord | ResultRecord) -> None:
            raise OSError("disk full")

    executor = FakeExecutor()

    with pytest.raises(OSError, match="disk full"):
        await dispatch(_call(), executor, BrokenLog())

    assert executor.commands == []


async def test_jsonl_log_appends_and_continues_numbering(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"

    await dispatch(_call(), FakeExecutor(), JsonlAuditLog(path))
    await dispatch(_call(), FakeExecutor(), JsonlAuditLog(path))

    entries = [json.loads(line) for line in path.read_text().splitlines()]
    assert [entry["seq"] for entry in entries] == [0, 1, 2, 3]
    assert path.stat().st_mode & 0o077 == 0
