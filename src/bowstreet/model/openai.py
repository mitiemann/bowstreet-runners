"""A client for an OpenAI-compatible chat-completions endpoint.

The request body is written out rather than hidden behind an SDK: on a
constrained-decoding server the body is what gets validated, so it should be
visible in the source.
"""

import json
import os
import ssl
from typing import Any

import httpx
from pydantic import BaseModel

from bowstreet.model.errors import ModelError

DEFAULT_BASE_URL = "http://localhost:8000/v1"
DEFAULT_MODEL = "Qwen/Qwen3-8B"


class OpenAIConfig(BaseModel):
    base_url: str = DEFAULT_BASE_URL
    model: str = DEFAULT_MODEL
    api_key: str | None = None
    timeout: float = 120.0

    @classmethod
    def from_env(cls) -> "OpenAIConfig":
        """Read ``BOWSTREET_BASE_URL``, ``BOWSTREET_MODEL``, ``BOWSTREET_API_KEY``."""
        return cls(
            base_url=os.environ.get("BOWSTREET_BASE_URL", DEFAULT_BASE_URL),
            model=os.environ.get("BOWSTREET_MODEL", DEFAULT_MODEL),
            api_key=os.environ.get("BOWSTREET_API_KEY"),
        )


class OpenAIModel:
    """One endpoint, one request per call."""

    def __init__(
        self,
        config: OpenAIConfig | None = None,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.config = config or OpenAIConfig.from_env()
        self._client = client

    async def query(
        self, messages: list[dict[str, Any]], **kwargs: Any
    ) -> dict[str, Any]:
        """POST ``messages`` and return the response body as the server sent it.

        ``kwargs`` are added to the request body as top-level fields, such as
        ``tools`` or ``temperature``. A ``model`` field replaces the configured
        one. Each value must be JSON-serialisable.
        """
        url = f"{self.config.base_url.rstrip('/')}/chat/completions"
        payload = {"model": self.config.model, "messages": messages, **kwargs}
        headers = (
            {"Authorization": f"Bearer {self.config.api_key}"}
            if self.config.api_key
            else {}
        )
        try:
            if self._client is not None:
                response = await self._client.post(url, json=payload, headers=headers)
            else:
                async with httpx.AsyncClient(
                    timeout=self.config.timeout, verify=ssl.create_default_context()
                ) as client:
                    response = await client.post(url, json=payload, headers=headers)
        except httpx.HTTPError as e:
            raise ModelError(f"{url}: {e}") from e
        if response.is_error:
            raise ModelError(f"{response.status_code} from {url}: {response.text}")
        return response.json()


def reply_text(body: dict[str, Any]) -> str:
    """The assistant text in a chat-completions body."""
    try:
        return body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as e:
        raise ModelError(f"unexpected response body: {json.dumps(body)[:500]}") from e
