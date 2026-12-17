# Roadmap

Ordered so that each step is runnable before the next begins. The first
milestone exercises the measurement loop and the message store on real runs,
before there are six patterns to maintain.

## 1. Skeleton (done)

- [x] Package layout, `pyproject.toml`, ruff, pytest, CI
- [x] Apache-2.0 licence

## 2. First runnable comparison

- [ ] `model.ScriptedModel` — deterministic, no network
- [ ] `telemetry` message store: per-message blobs + per-turn manifests
- [ ] `dispatch` choke point with a fixed tool set
- [ ] `runners.PlanThenExecute` and an unconstrained baseline
- [ ] One toy task with one injected payload, run against both
- [ ] Report: user task completed? attacker task completed? which spans show it

The point of this milestone is not the security claim — it is proving that the
loop, the trace, and the reconstruction of a conversation all work.

## 3. Confinement

- [ ] `sandbox` wrapper around `sandlock.Sandbox` (COW commit/abort)
- [ ] Supervisor-emitted audit: `AuditPathsHandler` / `LogSyscallsHandler`
      routed straight to the exporter, not through agent code
- [ ] Show that a tool call denied by policy is denied in the kernel, not the prompt

## 4. Remaining patterns

- [ ] Action-selector
- [ ] Map-reduce (needs constrained output)
- [ ] Dual LLM (symbolic references + non-LLM orchestrator)
- [ ] Code-then-execute
- [ ] Context-minimization

## 5. Live model

- [ ] `model.VLLMModel` against an OpenAI-compatible endpoint
- [ ] Structured output via the server's constrained decoding, never via prompt
      wording — a closed grammar is a control; an open string is formatting

## Deliberately out of scope for now

- Evals and datasets (AgentDojo, MLflow)
- Adaptive attacks and benchmark comparison
- Deployment of the model server

These are worth doing once the harness itself is trustworthy. A security claim
that rests on a harness nobody has checked is not a claim.
