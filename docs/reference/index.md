# API reference

Generated from the docstrings in `src/bowstreet/`. One page per core layer;
the import path names the layer you are touching.

| Layer | Role |
|---|---|
| [`runners`](runners.md) | The loop: a request in, supervised tool calls out. |
| [`dispatch`](dispatch.md) | The single choke point every tool call passes through. |
| [`sandbox`](sandbox.md) | Process confinement (sandlock). |
| [`model`](model.md) | The model interface: scripted and live implementations. |
| [`telemetry`](telemetry.md) | Spans and the content-addressed message store. |

The `cli` adapter is not documented here: it renders the harness and is not
part of its API.
