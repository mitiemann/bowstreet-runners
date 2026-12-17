"""The runner loop: a request in, supervised tool calls out.

This is where a pattern is made concrete. Each pattern (action-selector,
plan-then-execute, map-reduce, dual LLM, code-then-execute,
context-minimization) is a different way of deciding *which* tool calls may
happen given what has been read so far.

Nothing in this package imports a model provider directly; runners talk to
:mod:`bowstreet.model` and dispatch through :mod:`bowstreet.dispatch`.
"""
