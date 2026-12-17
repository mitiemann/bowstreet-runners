"""The model interface.

Two implementations, one protocol:

``ScriptedModel``
    Deterministic, no network. The default for tests and for comparing
    patterns, so that the topology is the only variable under measurement.

``VLLMModel``
    An async HTTP client for an OpenAI-compatible endpoint (vLLM on the GPU
    host), with structured output requested through the server's constrained
    decoding rather than through prompt wording.
"""
