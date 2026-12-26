# Connecting a model

Bow Street Runners talks to any server that speaks the OpenAI-compatible
chat-completions API. Where that server runs is up to you, and it matters for a
harness about trust: it decides who else sees the prompts, the tool results and
whatever the agent reads.

## Where the model can run

| Where | Examples | Who sees the traffic |
|---|---|---|
| **Your own machine** | [vLLM](https://docs.vllm.ai/), [llama.cpp](https://github.com/ggml-org/llama.cpp) server, [Ollama](https://ollama.com/), [LM Studio](https://lmstudio.ai/) | Nobody but you |
| **An inference server in your network** | A GPU workstation, or a dedicated appliance such as a [DenkBox](https://denkbox.eu) | Your network |
| **An inference server you run elsewhere** | vLLM on a cloud GPU or a rented server | You and the hosting provider |
| **A hosted or paid inference service** | OpenAI, OpenRouter, Together, Groq, … | The provider, under its terms |

Nothing in the harness depends on the choice: the same three settings point it
at any of them.

## Settings

| Variable | Meaning | Default |
|---|---|---|
| `BOWSTREET_BASE_URL` | Base URL of the API, **without** `/chat/completions` | `http://localhost:8000/v1` |
| `BOWSTREET_MODEL` | Model name as the server knows it | `Qwen/Qwen3-8B` |
| `BOWSTREET_API_KEY` | Bearer token, if the server needs one | none |

The defaults match a local vLLM server and live in
`src/bowstreet/model/openai.py`. `--base-url` and `--model` override the first
two for a single call; the API key deliberately has no option, so it never ends
up in your shell history.

### The base URL

`/chat/completions` is appended to `BOWSTREET_BASE_URL`, so give the base the
server documents. Many servers put their API under `/v1`, some under another
path; use whatever the server's documentation says. Typical values:

| Server | `BOWSTREET_BASE_URL` |
|---|---|
| vLLM, local | `http://localhost:8000/v1` |
| Ollama, local | `http://localhost:11434/v1` |
| A server in your network | `http://<host>/<path the server documents>` |
| OpenAI | `https://api.openai.com/v1` |
| OpenRouter | `https://openrouter.ai/api/v1` |

### HTTPS certificates

The server's certificate is checked against your system's trust store. A server
with a certificate from a private CA therefore works once that CA is installed
on your machine. To use a different bundle, set `SSL_CERT_FILE`.

## Keeping settings in `.env`

Keep your own values in a local `.env` and let `uv` load it, so nothing has to
be exported into the shell:

```console
cp .env.example .env
$EDITOR .env
uv run --env-file .env bowstreet ask "hello"
```

`.env` is git-ignored; `.env.example` is the committed template.

`--env-file` is a flag of `uv run`, not of `bowstreet`: uv sets the variables
for the process. The library itself only reads environment variables and never
opens a file, so the same code works unchanged under a service manager, in a
container, or in CI.

## Checking the connection

```console
uv run --env-file .env bowstreet ask "Say hello in one word."
uv run --env-file .env bowstreet ask --raw "hello"   # the whole response body
```

An error names the URL that was called and the server's answer, which is
usually enough to tell a wrong base URL (404), a missing key (401) and an
unknown model name apart. See [Command line](cli.md) for all options.
