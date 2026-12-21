# Bow Street Runners

*Supervising agents you cannot trust.*

If an LLM agent is your employee, how do you deal with the fact that it might
turn evil? Security calls this an insider threat: an agent that might be fooled,
or might be foul. Bow Street Runners is a harness for building, attacking and
measuring the controls that contain one.

Named for the [Bow Street Runners](https://en.wikipedia.org/wiki/Bow_Street_Runners)
(1749–1839): investigators attached to a magistrates' court rather than to the
force they policed. The harness borrows the shape — agents under supervision,
with an observer that is not the observed.

> **Status: scaffold.** The structure and tooling are in place; the layers are
> being filled in.

## The principle

Whether an agent was fooled or is foul cannot be told from the outside, so the
principles and processes should not care which. Bow Street Runners draws on
three traditions that already work this way:

- **Operating-system security**: confinement that limits what an action can
  do, whatever its intent, e.g. [sandlock](https://github.com/multikernel/sandlock),
  Landlock, seccomp, or kernel-level action policies such as
  [ActPlane](https://arxiv.org/abs/2606.25189).
- **Design patterns from the ML community**: control flow that limits what can
  still happen after untrusted text has been read, e.g.
  [*Design Patterns for Securing LLM Agents against Prompt Injections*](https://arxiv.org/abs/2506.08837).
- **Corporate insider-threat controls**: least privilege, separation of duties,
  four-eyes approval and audit trails nobody can edit, the rules companies
  apply to people they have to trust without being able to verify.

The harness is where these become runs that can be repeated and checked.

## What this is

A small, readable harness. Each of its layers is a place where a control can
hold or fail:

- **Control flow** — which tool calls may still happen once untrusted text has
  been read.
- **Tool mediation** — whether every call really passes one choke point.
- **Confinement** — whether a denied effect is denied by the kernel rather than
  by the prompt.
- **Observability** — whether the record of a run is evidence or only the
  agent's account of itself.

The aim is to turn claims about safe agent design into runs that can be
repeated and checked, and to distil the ones that hold into best practices.

### Control-flow patterns

One area of study is the design patterns from the paper above:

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

The controls under test are about control flow. A framework exists to own
control flow, so building inside one would mean writing the security-relevant
logic in someone else's loop. This harness is deliberately assembled from libraries — a model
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

### Documentation

The docs are built with [Zensical](https://zensical.org/) from `docs/` and the
docstrings in `src/` (via mkdocstrings); configuration is in `zensical.toml`.

```console
uv run --group docs zensical serve          # live preview
uv run --group docs zensical build --strict # what CI runs
```

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/).

### Pull requests and releases

`main` is squash-merged, so each PR becomes one commit whose subject is the
PR title. Titles follow [Conventional Commits](https://www.conventionalcommits.org/)
(`feat: …`, `fix: …`, `docs: …`; `!` after the type for a breaking change),
and CI checks them.

A release is made by hand: **Actions → Release → Run workflow**. It works out
the version from the PR titles merged since the last release, tags `vX.Y.Z`,
and creates a GitHub Release with the built package attached. Leave *dry run*
ticked to only see what the version would be. Locally:

```console
scripts/next-version.sh       # the next release's version
```

While the version is below 1.0, `feat` and breaking changes bump the minor
version and everything else bumps the patch version. From 1.0 on, breaking
changes bump the major version. The package's version is read from the latest
tag at build time; between releases it is a dev version such as
`0.1.1.dev3+g1a2b3c4`. Nothing is published to PyPI.

### Talking to a model

`bowstreet ask` sends one message to an OpenAI-compatible endpoint and prints
the reply. The endpoint, model name and API key come from `BOWSTREET_BASE_URL`,
`BOWSTREET_MODEL` and `BOWSTREET_API_KEY`, falling back to the defaults in
`src/bowstreet/model/openai.py`.

Keep your own values in a local `.env` (git-ignored) and let `uv` load it, so
nothing has to be exported into the shell:

```console
cp .env.example .env
$EDITOR .env
uv run --env-file .env bowstreet ask "hello"
```

`--env-file` is a `uv run` flag, not a `bowstreet` one: it sets the variables
for the process, which is why the library itself never reads a file. Without it
the defaults apply, or you can pass `--base-url` and `--model` per call.

`BOWSTREET_BASE_URL` is the base the server documents, without
`/chat/completions`; `/chat/completions` is appended to it. Some servers put
their API under `/v1` (vLLM: `http://localhost:8000/v1`), some do not; use
whatever the server documents.

## Licence

Apache-2.0. See [LICENSE](LICENSE).
