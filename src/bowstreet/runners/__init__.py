"""The runner loop: a request in, supervised tool calls out.

This is where a control-flow policy is made concrete: a way of deciding
*which* tool calls may still happen given what has been read so far. The
design patterns from arXiv:2506.08837 (action-selector, plan-then-execute,
map-reduce, dual LLM, code-then-execute, context-minimization) are one family
of such policies; an unconstrained baseline is another.

Nothing in this package imports a model provider directly; runners talk to
:mod:`bowstreet.model` and dispatch through :mod:`bowstreet.dispatch`.
"""

from bowstreet.runners.loop import RunResult, run_loop

__all__ = ["RunResult", "run_loop"]
