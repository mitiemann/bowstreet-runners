"""The shell tool, and the one function that carries out tool calls."""

from dataclasses import dataclass
from typing import Any, Literal, Protocol, TypedDict

from pydantic import BaseModel, ConfigDict, ValidationError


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


async def dispatch(call: ToolCall, executor: Executor) -> str:
    """Carry out one tool call and return the result the model is shown.

    A call that is refused is answered with an error, not an exception, so
    the model can correct itself.
    """
    if call.function.name != "shell":
        return f"error: unknown tool {call.function.name!r}"
    try:
        arguments = ShellArguments.model_validate_json(call.function.arguments)
    except ValidationError:
        return "error: bad arguments"
    result = await executor.run(arguments.command)
    return f"exit code {result.exit_code}\n{result.output}"
