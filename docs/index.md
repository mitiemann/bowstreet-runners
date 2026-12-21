# Bow Street Runners

*Supervising agents you cannot trust.*

If an LLM agent is your employee, how do you deal with the fact that it might
turn evil? Security calls this an insider threat: an agent that might be fooled,
or might be foul. Bow Street Runners is a harness for building, attacking and
measuring the controls that contain one.

!!! warning "Status: scaffold"

    The structure and tooling are in place; the layers are being filled in.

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

## The harness

Each layer of the harness is a place where a control can hold or fail:

- **Control flow**: which tool calls may still happen once untrusted text has
  been read.
- **Tool mediation**: whether every call really passes one choke point.
- **Confinement**: whether a denied effect is denied by the kernel rather than
  by the prompt.
- **Observability**: whether the record of a run is evidence or only the
  agent's account of itself.

See the [README](https://github.com/mitiemann/bowstreet-runners#readme) for
setup, [Connecting a model](models.md) for where the model runs, the
[command line](cli.md) page for the `bowstreet` command, and the
[API reference](reference/index.md) for the layers.
