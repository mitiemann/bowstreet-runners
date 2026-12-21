# Bow Street Runners

*Supervising agents you cannot trust.*

If an LLM agent is your employee, how do you deal with the fact that it might
turn evil? Security calls this an insider threat: an agent that might be fooled,
or might be foul. Bow Street Runners is a harness for building, attacking and
measuring the controls that contain one.

!!! warning "Status: scaffold"

    The structure and tooling are in place; the layers are being filled in.

Each layer of the harness is a place where a control can hold or fail:

- **Control flow**: which tool calls may still happen once untrusted text has
  been read.
- **Tool mediation**: whether every call really passes one choke point.
- **Confinement**: whether a denied effect is denied by the kernel rather than
  by the prompt.
- **Observability**: whether the record of a run is evidence or only the
  agent's account of itself.

See the [README](https://github.com/mitiemann/bowstreet-runners#readme) for
setup, and the [API reference](reference/index.md) for the layers.
