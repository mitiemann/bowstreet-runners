"""The model interface.

Two implementations, one protocol:

``ScriptedModel``
    Deterministic, no network. The default for tests and for comparing
    patterns, so that the topology is the only variable under measurement.

``OpenAIModel``
    An async HTTP client for an OpenAI-compatible endpoint, with structured
    output requested through the server's constrained decoding rather than
    through prompt wording.

The protocol is structural: an implementation does not import this package to
be a model, it only has to answer ``query``.
"""

from typing import Any, Protocol


class Model(Protocol):
    """Anything that can answer a list of chat messages."""

    async def query(
        self, messages: list[dict[str, Any]], **kwargs: Any
    ) -> dict[str, Any]:
        """Return the response body for ``messages``, as the server sent it."""
        ...
