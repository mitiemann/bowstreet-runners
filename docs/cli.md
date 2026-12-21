# Command line

The `bowstreet` command is the terminal adapter: it parses arguments, calls the
harness, and renders the result. It is not part of the harness API. The core
layers never import it (enforced by `tests/test_layering.py`), so it is
documented here and not in the [API reference](reference/index.md).

Install it with the `cli` extra:

```console
pip install 'bowstreet-runners[cli]'
```

## `bowstreet ask`

Send one message to an OpenAI-compatible endpoint and print the reply. No tools,
no loop.

```console
uv run --env-file .env bowstreet ask "hello"
```

| Option | Default | Meaning |
|---|---|---|
| `--model`, `-m` | `$BOWSTREET_MODEL` | Model name |
| `--base-url` | `$BOWSTREET_BASE_URL` | Endpoint base, without `/chat/completions` |
| `--system`, `-s` | none | Optional system message |
| `--temperature`, `-t` | server default | Sampling temperature |
| `--max-tokens` | server default | Cap on generated tokens |
| `--raw` | off | Print the whole response body as JSON |

The API key is read from `BOWSTREET_API_KEY` and is never taken as an option,
so it does not end up in shell history.

## Source

::: bowstreet.cli.main
    options:
      show_root_heading: false
