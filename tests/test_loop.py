"""The tool loop, driven by a scripted model and an executor that runs nothing."""

import json
from typing import Any

import pytest

from bowstreet.dispatch import ExecutionResult
from bowstreet.model import ModelError, ScriptedModel
from bowstreet.runners import run_loop
from bowstreet.telemetry import MemoryAuditLog

DONE: dict[str, Any] = {"role": "assistant", "content": "done"}


class FakeExecutor:
    def __init__(self) -> None:
        self.commands: list[str] = []

    async def run(self, command: str) -> ExecutionResult:
        self.commands.append(command)
        return ExecutionResult(0, "(fake output)")


def _call(arguments: str, name: str = "shell") -> dict[str, Any]:
    function = {"name": name, "arguments": arguments}
    return {
        "role": "assistant",
        "content": None,
        "tool_calls": [{"id": "1", "type": "function", "function": function}],
    }


def _shell(command: str) -> dict[str, Any]:
    return _call(json.dumps({"command": command}))


async def test_command_reaches_the_executor_and_result_the_model() -> None:
    model, executor = ScriptedModel(_shell("rm -rf /"), DONE), FakeExecutor()

    result = await run_loop(model, executor, MemoryAuditLog(), "tidy up")

    assert result.finished
    assert executor.commands == ["rm -rf /"]
    assert model.queries[1][-1] == {
        "role": "tool",
        "tool_call_id": "1",
        "content": "exit code 0\n(fake output)",
    }


@pytest.mark.parametrize(
    "call",
    [
        _call("{}", name="sudo"),
        _call("not json"),
        _call("{}"),
        _call('{"command": 1}'),
        _call('{"command": "ls", "user": "root"}'),
    ],
)
async def test_refused_call_is_not_executed(call: dict[str, Any]) -> None:
    executor = FakeExecutor()

    result = await run_loop(ScriptedModel(call, DONE), executor, MemoryAuditLog(), "go")

    assert executor.commands == []
    assert result.messages[-2]["content"].startswith("error:")


async def test_round_limit_stops_the_loop() -> None:
    model, executor = ScriptedModel(*[_shell("ls")] * 10), FakeExecutor()

    result = await run_loop(model, executor, MemoryAuditLog(), "loop", max_rounds=3)

    assert not result.finished
    assert len(executor.commands) == 3


async def test_exhausted_script_raises_model_error() -> None:
    with pytest.raises(ModelError, match="script exhausted"):
        await run_loop(ScriptedModel(), FakeExecutor(), MemoryAuditLog(), "go")


async def test_malformed_reply_raises_model_error() -> None:
    model = ScriptedModel({"tool_calls": [{"function": {}}]})

    with pytest.raises(ModelError, match="unexpected response body"):
        await run_loop(model, FakeExecutor(), MemoryAuditLog(), "go")
