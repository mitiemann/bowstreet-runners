# Bow Street Runners

An agent harness for testing agent-harness security and best practices.

!!! warning "Status: scaffold"

    The structure and tooling are in place; the layers are being filled in.

The harness is a place where the security properties of an agent harness can be
built, attacked and measured. Each layer is a place where a control can hold or
fail:

- **Control flow**: which tool calls may still happen once untrusted text has
  been read.
- **Tool mediation**: whether every call really passes one choke point.
- **Confinement**: whether a denied effect is denied by the kernel rather than
  by the prompt.
- **Observability**: whether the record of a run is evidence or only the
  agent's account of itself.

See the [README](https://github.com/mitiemann/bowstreet-runners#readme) for
setup, and the [API reference](reference/index.md) for the layers.
