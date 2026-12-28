"""A model that replays a script, so that tests decide what "the model" does."""

import copy
from typing import Any

from bowstreet.model.errors import ModelError


class ScriptedModel:
    """Answers each query with the next scripted assistant message.

    ``queries`` keeps a copy of the messages of every query, so a test can
    check what the model was shown.
    """

    def __init__(self, *replies: dict[str, Any]) -> None:
        self._replies = list(replies)
        self.queries: list[list[dict[str, Any]]] = []

    async def query(
        self, messages: list[dict[str, Any]], **kwargs: Any
    ) -> dict[str, Any]:
        """Return the next reply, shaped as a chat-completions body."""
        self.queries.append(copy.deepcopy(messages))
        if len(self.queries) > len(self._replies):
            raise ModelError(f"script exhausted after {len(self._replies)} replies")
        reply = copy.deepcopy(self._replies[len(self.queries) - 1])
        return {"choices": [{"message": reply}]}
