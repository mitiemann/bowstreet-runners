"""The ``bowstreet`` command.

The command surface is deliberately thin: it parses arguments, calls the
harness, and renders the result. Anything that decides *what* happens belongs
in a core layer, not here.
"""

import asyncio
import json

import typer

from bowstreet import __version__
from bowstreet.model.openai import ModelError, OpenAIConfig, OpenAIModel, reply_text

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="An agent harness for testing agent-harness security and best practices.",
)


def _show_version(value: bool) -> None:
    if value:
        typer.echo(f"bowstreet {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=_show_version,
        is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    """An agent harness for testing agent-harness security and best practices."""


@app.command()
def ask(
    prompt: str = typer.Argument(..., help="Message to send to the model."),
    model: str | None = typer.Option(
        None, "--model", "-m", help="Model name (default: $BOWSTREET_MODEL)."
    ),
    base_url: str | None = typer.Option(
        None,
        "--base-url",
        help="OpenAI-compatible endpoint (default: $BOWSTREET_BASE_URL).",
    ),
    system: str | None = typer.Option(
        None, "--system", "-s", help="Optional system message."
    ),
    temperature: float | None = typer.Option(
        None, "--temperature", "-t", help="Sampling temperature."
    ),
    max_tokens: int | None = typer.Option(
        None, "--max-tokens", help="Cap on generated tokens."
    ),
    raw: bool = typer.Option(
        False, "--raw", help="Print the whole response body as JSON."
    ),
) -> None:
    """Send one message to the model and print the reply. No tools, no loop."""
    config = OpenAIConfig.from_env()
    if model:
        config.model = model
    if base_url:
        config.base_url = base_url

    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": prompt})

    kwargs: dict[str, object] = {}
    if temperature is not None:
        kwargs["temperature"] = temperature
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens

    try:
        body = asyncio.run(OpenAIModel(config).query(messages, **kwargs))
        if raw:
            typer.echo(json.dumps(body, indent=2))
        else:
            typer.echo(reply_text(body))
    except ModelError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(1) from e
