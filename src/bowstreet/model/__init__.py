"""The model interface.

Two implementations, one protocol:

``ScriptedModel``
    Deterministic, no network. The default for tests and for comparing
    patterns, so that the topology is the only variable under measurement.

``OpenAIModel``
    An async HTTP client for an OpenAI-compatible endpoint, with structured
    output requested through the server's constrained decoding rather than
    through prompt wording.
"""
