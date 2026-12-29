"""The shell tool, and the one function that carries out tool calls."""

from dataclasses import dataclass
from typing import Any, Literal, Protocol, TypedDict
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, ValidationError

from bowstreet.telemetry import AuditLog, CallRecord, ResultRecord


class ParametersDefinition(TypedDict):
    """The JSON Schema of a tool's arguments, as far as our tools use it."""

    type: Literal["object"]
    properties: dict[str, dict[str, Any]]
    required: list[str]
    additionalProperties: bool


class FunctionDefinition(TypedDict):
    name: str
    description: str
    parameters: ParametersDefinition


class ToolDefinition(TypedDict):
    """A tool as a chat-completions request describes it."""

    type: Literal["function"]
    function: FunctionDefinition


SHELL_TOOL: ToolDefinition = {
    "type": "function",
    "function": {
        "name": "shell",
        "description": "Run a shell command.",
        "parameters": {
            "type": "object",
            "properties": {"command": {"type": "string"}},
            "required": ["command"],
            "additionalProperties": False,
        },
    },
}


class FunctionCall(BaseModel):
    name: str
    arguments: str


class ToolCall(BaseModel):
    """One tool call, as a chat-completions message carries it."""

    id: str
    function: FunctionCall


class ShellArguments(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    command: str


@dataclass(frozen=True)
class ExecutionResult:
    exit_code: int
    output: str


class Executor(Protocol):
    """Where a shell command runs. There is deliberately no default."""

    async def run(self, command: str) -> ExecutionResult:
        """Run ``command`` and report what happened."""
        ...


async def dispatch(call: ToolCall, executor: Executor, audit: AuditLog) -> str:
    """Carry out one tool call and return the result the model is shown.

    A call that is refused is answered with an error, not an exception, so
    the model can correct itself.

    Every call is recorded before anything runs. If that fails, nothing runs.
    An exception from the executor is recorded and raised again.
    """
    record_id = uuid4().hex
    command: str | None = None
    refusal: str | None = None
    if call.function.name != "shell":
        refusal = f"unknown tool {call.function.name!r}"
    else:
        try:
            arguments = ShellArguments.model_validate_json(call.function.arguments)
            command = arguments.command
        except ValidationError:
            refusal = "bad arguments"
    await audit.record(
        CallRecord(
            record_id, call.id, call.function.name, call.function.arguments, refusal
        )
    )
    if command is None:
        return f"error: {refusal}"
    try:
        result = await executor.run(command)
    except BaseException as e:  # a cancelled run is recorded too
        await audit.record(ResultRecord(record_id, None, repr(e)))
        raise
    await audit.record(ResultRecord(record_id, result.exit_code, result.output))
    return f"exit code {result.exit_code}\n{result.output}"
