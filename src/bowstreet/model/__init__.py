"""The model interface.

Two implementations, one protocol:

``ScriptedModel``
    Deterministic, no network. The default for tests and experiments, so
    that the harness under test is the only variable being measured.

``OpenAIModel``
    An async HTTP client for an OpenAI-compatible endpoint, with structured
    output requested through the server's constrained decoding rather than
    through prompt wording.

The protocol is structural: an implementation does not import this package to
be a model, it only has to answer ``query``.
"""

from typing import Any, Protocol

from bowstreet.model.errors import ModelError
from bowstreet.model.scripted import ScriptedModel

__all__ = ["Model", "ModelError", "ScriptedModel"]


class Model(Protocol):
    """Anything that can answer a list of chat messages."""

    async def query(
        self, messages: list[dict[str, Any]], **kwargs: Any
    ) -> dict[str, Any]:
        """Return the response body for ``messages``, as the server sent it.

        ``kwargs`` are further fields of the request body, such as ``tools``
        or ``temperature``. Each value must be JSON-serialisable.
        """
        ...
