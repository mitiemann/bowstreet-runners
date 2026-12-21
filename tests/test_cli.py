"""The CLI is a thin adapter: it starts, it reports the version, it exits."""

from typing import Any, NoReturn

import pytest
from typer.testing import CliRunner

import bowstreet
from bowstreet.cli.main import app
from bowstreet.model.openai import ModelError, OpenAIModel

runner = CliRunner()

COMPLETION: dict[str, Any] = {
    "choices": [{"message": {"role": "assistant", "content": "hello"}}]
}


def test_version_flag() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert bowstreet.__version__ in result.stdout


def test_no_arguments_shows_help() -> None:
    result = runner.invoke(app, [])
    assert "cannot trust" in result.stdout


def test_ask_prints_reply(monkeypatch: pytest.MonkeyPatch) -> None:
    async def query(
        self: OpenAIModel, messages: list[dict[str, Any]], **kwargs: Any
    ) -> dict[str, Any]:
        return COMPLETION

    monkeypatch.setattr(OpenAIModel, "query", query)
    result = runner.invoke(app, ["ask", "hi"])
    assert result.exit_code == 0
    assert "hello" in result.stdout


def test_ask_reports_model_error(monkeypatch: pytest.MonkeyPatch) -> None:
    async def query(
        self: OpenAIModel, messages: list[dict[str, Any]], **kwargs: Any
    ) -> NoReturn:
        raise ModelError("boom")

    monkeypatch.setattr(OpenAIModel, "query", query)
    result = runner.invoke(app, ["ask", "hi"])
    assert result.exit_code == 1
    assert "boom" in result.output
