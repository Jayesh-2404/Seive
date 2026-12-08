# Sieve

Sieve is a local filter for coding agents. It compresses noisy shell output,
keeps the original, and gives the agent a ref to recover it. In OpenCode it
runs automatically. The agent does not choose a tool or change its workflow.

The goal is simple: the same answer, fewer tokens, nothing lost.

## The problem

A failing test suite or build log can dump thousands of lines. Most of it is
repeated progress, passing tests, or lines the agent already saw. The agent pays
for all of it on every step, then reads the same errors again.

Sieve keeps the signal: errors, warnings, paths, numbers, the first lines and
the last lines. It drops the noise. Every original is written to `~/.sieve` and
can be expanded by ref, so compression is lossy but recoverable.

## Install

Requires Python 3.11+ and OpenCode. Install from GitHub until the first PyPI
release:

```sh
pipx install "git+https://github.com/Jayesh-2404/Seive.git@v0.8.0"
sieve init
```

For development:

```sh
pip install -e ".[dev]"
```

`sieve init` writes the plugin to `~/.config/opencode/plugins/sieve.js`.
OpenCode reloads plugins automatically. Use OpenCode normally. Check estimated
savings:

```sh
sieve stats
```

On the first noisy command, the plugin starts a local daemon with
`sieve serve`. It binds `127.0.0.1:43117`, needs no API key and sends nothing
off the machine.

## What it looks like

A shell result over 1,000 estimated tokens is compressed under an 800-token
budget. The result keeps a footer:

```text
...failed tests and the tail of the log...

[sieve] 12725 -> 800 tokens (93.7% saved), 2001 -> 41 lines. Recover: sieve original 4f9c2a1b7d3e5f60 (--start N --end M, 1-based)
```

The agent can recover any byte with:

```sh
sieve original 4f9c2a1b7d3e5f60
```

Diffs, `sieve` commands and outputs under the threshold pass through unchanged.
If the daemon is down, the plugin fails open: the model gets the original output.

## Measured

These are compression checks on real and synthetic inputs. They are not a
task-success benchmark.

| Input | Before | After | Saved |
|---|---:|---:|---:|
| Real build log, budget 120 | 571 | 120 | 79.0% |
| Synthetic 2,000-line log, budget 300 | 37,016 | 296 | 99.2% |
| 2,000-line local fixture, budget 300 | 13,006 | 171 | 98.7% |

The first two rows are from the v0.5 research record. The last row is a local
check on `sieve compress`. See `docs/ARCHIVE/RESEARCH.md` for the retrieval and
no-tools context pilots. Those pilots do not prove that the plugin preserves
task success; that benchmark is still open.

## Limits

- Compression is lossy. The original is one tool call away.
- v0.7 compresses shell output only. `read`, `grep` and editor results pass
  through, because exact code and paths matter more than the savings.
- OpenCode is the only automatic adapter today. The proxy is experimental and
  supports Anthropic Messages and OpenAI Chat/Responses over HTTP.
- The daemon is unauthenticated and bound to loopback. Do not expose it.
- The health check and HTTP call add a few milliseconds per compressed call.
  The first call in a session pays a second or two to start the daemon.
- The retrieval/MCP layer is still in the package as an experimental surface.
  It is not installed by default.

## How it works

```text
OpenCode tool result
        |
        v
sieve.js plugin  -- HTTP -->  sieve serve (local daemon)
        |                           |
        |                           +--> detect kind: log, test, JSON, CSV, HTML
        |                           +--> pack: errors + head + tail, under budget
        |                           +--> store original, return ref
        v
compressed result + recovery footer
```

No model call, no embeddings, no external network. The compressor is deterministic and
the token count uses `tiktoken/cl100k_base` when available.

## Proxy (experimental)

The proxy is the harness-agnostic path. It forwards Anthropic Messages and
OpenAI Chat/Responses requests, compresses tool results in the request body, and
streams the upstream response back.

```sh
sieve proxy
```

Point a harness at it:

```sh
# Claude Code
ANTHROPIC_BASE_URL=http://127.0.0.1:8787 claude

# OpenAI-compatible harnesses
OPENAI_BASE_URL=http://127.0.0.1:8787/v1 codex
```

`SIEVE_ANTHROPIC_URL` and `SIEVE_OPENAI_URL` set the upstreams. The proxy
passes provider auth headers through and does not store them. It is early:
subscription auth and WebSocket transports are not supported yet; use API keys.

## Commands

| Command | Use |
|---|---|
| `sieve init` | install the OpenCode plugin |
| `sieve uninstall` | remove the plugin, MCP server, and commands |
| `sieve serve` | run the compression daemon (the plugin starts it) |
| `sieve proxy` | run the experimental provider proxy (default port 8787) |
| `sieve stats` | show estimated compression savings (`--all` includes research calls) |
| `sieve doctor` | check Python, cache, store, daemon, and the plugin |
| `sieve clean` | delete old originals (use `--days N` or `--all`) |
| `sieve original <ref>` | recover an original (use `--start` / `--end` for a slice) |
| `sieve compress <file>` | compress a file or stdin |
| `sieve mcp` | run the optional repository-retrieval MCP server |
| `sieve query` / `sieve read` | use the retrieval engine from the CLI |

The retrieval server and the `/sieve` commands are for the research track.
Install the optional dependencies first, then the surface you want:

```sh
pip install -e ".[retrieval]"
sieve init --mcp --commands
```

## Configuration

Environment variables, read by the plugin:

| Variable | Default | Meaning |
|---|---|---|
| `SIEVE_DAEMON_URL` | `http://127.0.0.1:43117` | daemon address |
| `SIEVE_BUDGET` | `800` | target tokens per compressed result |
| `SIEVE_MIN_TOKENS` | `1000` | skip smaller results |
| `SIEVE_MIN_SAVED_PCT` | `20` | keep the original if the reduction is smaller (and under 100 tokens) |
| `SIEVE_TOOLS` | `shell,bash` | tool names to intercept |
| `SIEVE_BIN` | `sieve` | daemon executable |
| `SIEVE_RETENTION_DAYS` | `7` | delete originals older than this |
| `SIEVE_STORE_MAX_BYTES` | `536870912` | cap the original store at 512 MiB |
| `SIEVE_ANTHROPIC_URL` | `https://api.anthropic.com` | proxy upstream for Anthropic |
| `SIEVE_OPENAI_URL` | `https://api.openai.com` | proxy upstream for OpenAI |

The stored copy is redacted for common secrets and pruned by age and size. The
model still sees the tool output; redaction protects `~/.sieve`, not the
agent's context. Use `sieve clean` to prune now, or delete `~/.sieve` to clear
the cache.

## Development

```sh
pip install -e ".[dev]"
python -m pytest -q
python -m ruff check sieve tests
node --input-type=module --check - < sieve/templates/opencode.js
```

Docker builds the daemon:

```sh
docker build -t sieve .
docker run -p 127.0.0.1:43117:43117 sieve
```

The research record, including the six-task benchmark and the negative results,
starts at `docs/ARCHIVE/RESEARCH.md`.
