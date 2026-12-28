"""The OpenAI-compatible client, exercised against a mock transport.

Nothing here touches the network: the point is the request we send and the
handling of what comes back, not the server.
"""

import json
import ssl
from collections.abc import Callable
from typing import Any

import httpx
import pytest

from bowstreet.model.openai import ModelError, OpenAIConfig, OpenAIModel, reply_text

COMPLETION = {
    "choices": [{"message": {"role": "assistant", "content": "hello"}}],
}


def _model(
    handler: Callable[[httpx.Request], httpx.Response], api_key: str | None = None
) -> OpenAIModel:
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return OpenAIModel(
        OpenAIConfig(base_url="http://test/v1", model="m", api_key=api_key),
        client=client,
    )


async def test_own_client_verifies_against_the_system_store(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: dict[str, Any] = {}
    real_client = httpx.AsyncClient

    def client(**kwargs: Any) -> httpx.AsyncClient:
        seen.update(kwargs)
        transport = httpx.MockTransport(lambda _: httpx.Response(200, json=COMPLETION))
        return real_client(transport=transport)

    monkeypatch.setattr(httpx, "AsyncClient", client)
    await OpenAIModel(OpenAIConfig()).query([])

    context = seen["verify"]
    assert isinstance(context, ssl.SSLContext)
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname


async def test_query_posts_chat_completion() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json=COMPLETION)

    body = await _model(handler).query(
        [{"role": "user", "content": "hi"}], temperature=0.0
    )

    assert body == COMPLETION
    assert seen["url"] == "http://test/v1/chat/completions"
    assert seen["body"] == {
        "model": "m",
        "messages": [{"role": "user", "content": "hi"}],
        "temperature": 0.0,
    }


async def test_api_key_becomes_bearer_header() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers.get("authorization")
        return httpx.Response(200, json=COMPLETION)

    await _model(handler, api_key="secret").query([{"role": "user", "content": "hi"}])
    assert seen["auth"] == "Bearer secret"


async def test_no_api_key_sends_no_authorization() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers.get("authorization")
        return httpx.Response(200, json=COMPLETION)

    await _model(handler).query([{"role": "user", "content": "hi"}])
    assert seen["auth"] is None


async def test_error_status_raises_model_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, text="bad request")

    with pytest.raises(ModelError, match="400"):
        await _model(handler).query([{"role": "user", "content": "hi"}])


async def test_transport_failure_raises_model_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused")

    with pytest.raises(ModelError, match="refused"):
        await _model(handler).query([{"role": "user", "content": "hi"}])


def test_reply_text_extracts_content() -> None:
    assert reply_text(COMPLETION) == "hello"


def test_reply_text_rejects_unexpected_body() -> None:
    with pytest.raises(ModelError, match="unexpected response body"):
        reply_text({"error": "nope"})


def test_config_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOWSTREET_BASE_URL", "http://env/v1")
    monkeypatch.setenv("BOWSTREET_MODEL", "env-model")
    monkeypatch.setenv("BOWSTREET_API_KEY", "env-key")

    config = OpenAIConfig.from_env()

    assert (config.base_url, config.model, config.api_key) == (
        "http://env/v1",
        "env-model",
        "env-key",
    )
