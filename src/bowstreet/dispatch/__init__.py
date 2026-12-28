"""The single choke point for tool calls.

Every tool invocation — wherever it originates — passes through this package
before it can have an effect. That is the whole point: a control that is not
on every path is not a control (see the reference-monitor test:
complete mediation, tamperproof, verifiable).

Policies are enforced here, not in prompts.
"""

from bowstreet.dispatch.shell import (
    SHELL_TOOL,
    ExecutionResult,
    Executor,
    ToolCall,
    dispatch,
)

__all__ = ["SHELL_TOOL", "ExecutionResult", "Executor", "ToolCall", "dispatch"]
