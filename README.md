# Bow Street Runners

An agent harness for studying prompt-injection defences, one design pattern at
a time.

Named for the [Bow Street Runners](https://en.wikipedia.org/wiki/Bow_Street_Runners)
(1749–1839): investigators attached to a magistrates' court rather than to the
force they policed. The harness borrows the shape — agents under supervision,
with an observer that is not the observed.

> **Status: scaffold.** The structure and tooling are in place; the layers are
> being filled in. See [`docs/roadmap.md`](docs/roadmap.md).

## What this is

A small, readable harness that makes the design patterns from
[*Design Patterns for Securing LLM Agents against Prompt Injections*](https://arxiv.org/abs/2506.08837)
concrete and comparable:

| Pattern | The idea, in one line |
|---|---|
| Action-selector | The model chooses from a fixed set of calls; results never feed back. |
| Plan-then-execute | The plan is fixed before untrusted data is read. |
| Map-reduce | Each untrusted item is processed in isolation; outputs are constrained. |
| Dual LLM | A privileged planner never reads untrusted text; a quarantined model never acts. |
| Code-then-execute | Control flow is a program, frozen before data is touched. |
| Context-minimization | The request is removed from context once it has done its job. |

Each pattern is a different answer to one question: **after untrusted text has
been read, what may still happen?**

## Why there is no agent framework here

The patterns are about control flow. A framework exists to own control flow, so
building inside one would mean writing the security-relevant logic in someone
else's loop. This harness is deliberately assembled from libraries — a model
client, a dispatcher, a sandbox, a tracer — so that every decision is visible
in the source.

## Layout

```
src/bowstreet/
├── runners/     # the loop: a request in, supervised tool calls out
├── dispatch/    # the single choke point every tool call passes through
├── sandbox/     # process confinement (sandlock)
├── model/       # ScriptedModel, OpenAIModel
├── telemetry/   # spans + content-addressed message store
└── cli/         # the terminal adapter (typer); not imported by the layers above
```

The first five are the harness; `cli/` is a renderer of it. Adapters depend on
the core, never the other way round — `tests/test_layering.py` enforces that,
so the same loop can be driven by a terminal, a webservice, or a test without
being forked. `typer` is therefore an extra, not a core dependency:

```console
pip install 'bowstreet-runners[cli]'
```

The distribution is `bowstreet-runners`; the import root is `bowstreet`. So:

```console
pip install bowstreet-runners
```

```python
from bowstreet.runners import ...  # the layer is in the import path
```

## Development

```console
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/).

## Licence

Apache-2.0. See [LICENSE](LICENSE).
