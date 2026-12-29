"""The unconstrained baseline: every requested call goes to dispatch."""

from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ValidationError

from bowstreet.dispatch import SHELL_TOOL, Executor, ToolCall, dispatch
from bowstreet.model import Model, ModelError
from bowstreet.telemetry import AuditLog


class _Reply(BaseModel):
    content: str | None = None
    tool_calls: list[ToolCall] | None = None


class _Choice(BaseModel):
    message: _Reply


class _Body(BaseModel):
    choices: list[_Choice]


@dataclass(frozen=True)
class RunResult:
    messages: list[dict[str, Any]]
    finished: bool
    """False if the round limit stopped the run."""


async def run_loop(
    model: Model,
    executor: Executor,
    audit: AuditLog,
    prompt: str,
    *,
    max_rounds: int = 10,
) -> RunResult:
    """Query the model and carry out its tool calls until it stops asking.

    One round is one query. The calls of the last allowed round still run.
    """
    messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
    for _ in range(max_rounds):
        body = await model.query(messages, tools=[SHELL_TOOL])
        try:
            reply = _Body.model_validate(body).choices[0].message
        except (ValidationError, IndexError) as e:
            raise ModelError(f"unexpected response body: {e}") from e
        message: dict[str, Any] = {"role": "assistant", "content": reply.content}
        if reply.tool_calls:
            message["tool_calls"] = [
                {"type": "function", **call.model_dump()} for call in reply.tool_calls
            ]
        messages.append(message)
        if not reply.tool_calls:
            return RunResult(messages, finished=True)
        for call in reply.tool_calls:
            result = await dispatch(call, executor, audit)
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": result}
            )
    return RunResult(messages, finished=False)
