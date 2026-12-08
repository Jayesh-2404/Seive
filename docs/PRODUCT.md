# Sieve: product review and direction

Status: 2026-12-08. This is the canonical product decision document.
`ARCHIVE/RESEARCH.md`, `ARCHIVE/REMAINING.md`, and the other v0.5 documents are
historical research, not the product plan.

## 1. The verdict

I read the code, ran the tests (53 pass), inspected the real usage log, and tore
down Caveman's actual implementation. The blunt version:

- **As a project: strong.** A working deterministic compressor, a recovery
  store, an eval harness, honest negative results, and a clear insight.
- **As a product: not yet.** It is three products in one repo (compression
  plugin, retrieval engine, conversation memory), and the one it leads with is
  already a free feature of a 125k-star competitor backed by YC.
- **As a company: not fundable in this shape.** No buyer, no distribution, no
  proof of task success, no license, and the package name is taken.

I would hire the builder. I would not fund this positioning. The fix is not
more code. It is one lane, one proof, one distribution path.

## 2. The identity crisis is real

The repo says "automatic, recoverable context compression for coding agents."
The synopsis and half the docs say retrieval, allocator, memory, embeddings.
`sieve stats` reports 92.2% saved across 184 calls, but 55 of those calls are
`query` and `read` from the research surface, not the product plugin. The README
calls retrieval "experimental," but it is still installed, documented, and
counted in the headline.

You cannot sell "better memory" and "fewer tokens" at the same time. They have
different buyers, different proofs, and different competitors. Pick compression.
It is the only one with working code, a real user path, and a measurable
outcome.

## 3. Limitations

| Limitation | Evidence | Consequence |
|---|---|---|
| **Positioning** | "Fewer tokens" is a metric, not a job. No user segment, buyer, or price in the repo. | Nobody knows who this is for or why they should pay. |
| **Proof** | Six tasks, one run per arm, both arms 6/6, no tools, author-scored. | It proves localization on easy questions, not task success or cost savings. |
| **Reliability** | Plugin auto-start failed on four real sessions (Nov 29, Dec 1, Dec 2, Dec 6) in `~/.sieve/plugin.log`. | It fails open silently; users think it is working while saving nothing. |
| **Integration** | One OpenCode adapter: a 157-line JS plugin against a hook that is not a stable public API. | No Claude Code, Codex, Cursor, Gemini CLI, or generic proxy. |
| **Compression quality** | Regex heuristics. JSON keeps keys and a preview, CSV keeps 8 rows, logs keep error lines, then head/tail packing. No fidelity metric. | It can preserve the wrong thing and drop the value the task needed. |
| **Tokenizer mismatch** | Plugin threshold uses `length / 4`; daemon uses tiktoken. | The plugin can skip text the daemon would compress, or vice versa. |
| **Security and privacy** | Raw originals are unencrypted and unbounded (1.25 MB across 93 files here). No retention, cleanup, redaction, or threat model. | Tool output can contain secrets and grows without limit. |
| **Packaging** | No `LICENSE`. PyPI `sieve` is taken by an XML utility (0.1.9). `pip install -e .` is not a user install. | A user cannot legally or practically install it. |
| **Repo structure** | Product, research, eval artifacts, generated sample repo, and 15 overlapping docs. v0.5 and v0.6 claims coexist. | A newcomer cannot tell what is current. This is the "AI slop" signal. |
| **Competition** | Caveman (125k stars, 30+ agents, 16 compressors, proxy, MCP, YC), Subconscious ($5.1M), Morph FlashCompact, native compaction from Anthropic and OpenAI. | The generic compression layer is commoditized. |
| **Brand** | Folder `Seive`, package `sieve`, product image `seive`. README admits the command is not `seive`. | It looks unfinished before the demo starts. |

The core code is not slop. It is a coherent small codebase with tests. The slop
is the perimeter: too many surfaces, too many claims, too many docs, and no
single buyer.

## 4. What is actually good

- Deterministic, local, no model call, no network. Byte-exact recovery with line
  ranges.
- Fails open by design.
- Content-addressed store, event log, stats.
- Honest research culture: negative results for embeddings, graph boost, and the
  allocator are documented. That is rare and valuable.
- The eval harness and answer-key method can become the differentiator.
- 53 tests, CI, small codebase.

The insight is real: the agent should not pay for noise, and the original should
be one call away. The execution is a prototype, not a product.

## 5. Caveman teardown: what it is and how it actually works

**What it is.** Open-source (Apache-2.0) local proxy, engine, and skill for
coding agents. 125,519 GitHub stars as of 2026-12-08. YC-backed. Supports 30+
agents. It wraps the agent you already use and claims 42.9% cheaper Claude Code
sessions on 32 tasks (their measurement).

**Actual implementation.**

- `caveman-proxy`: a loopback HTTP gateway and base-URL swap. Provider adapters
  for Anthropic Messages, OpenAI Chat Completions, OpenAI Responses, and Gemini
  GenerateContent. Handles streaming, auth, zstd request bodies, and usage
  capture. Supports a shared/VPC deployment with a bearer token.
- `caveman-engine`: a Go binary with four stable operations: `Compress`,
  `Retrieve`, `Detect`, `Stats`. Sixteen compressors: JSON, logs, test
  reports, code, diffs, search results, text, HTML, tables, config, tool
  schemas, TOON, accessibility trees, repetition, and terminal output.
  Compressors are pure byte transforms. The engine stores originals in a SQLite
  CCR store with a 512 MiB cap and fails open when storage is unavailable.
- `caveman-mcp`: recovery tools inside the agent. Compressed blocks carry
  `ccr_...` handles; the agent can retrieve exact bytes.
- Agent profiles: data files that inject a base URL, hooks, plugins, or env
  vars per harness. The OpenCode profile, for example, injects
  `OPENCODE_CONFIG_CONTENT` with a `baseURL` pointing at the proxy and an
  `X-Cave-Agent` header. Claude Code and Codex get native hooks.
- Install: one npm CLI detects installed agents, wraps them, and leaves plain
  `claude`, `codex`, `opencode` working through the proxy.

**Why this matters.** Caveman already owns the generic "compress tool output
for any agent" category, with more compressors, more integrations, more proof,
and more distribution. Rebuilding that is a losing move. The only way to
compete is to be different on a dimension Caveman is weak on.

**Where Caveman is weak.**

- Breadth over depth. Meme brand. Consumer/prosumer. Model routing and a cloud
  account add surface area.
- Their own honest numbers admit the output voice can be net-negative; input
  compression is the real win, and cache accounting can erase it.
- Enterprise policy, audit, retention, redaction, and "prove no quality loss"
  are not the brand.
- Setup is invasive: it wraps agents and injects config. Some teams will not
  allow that.

## 6. The product I would build

**One sentence.** Sieve is the local context gateway for coding agents: it cuts
what the model reads, keeps every original recoverable, and proves the answer
did not change.

**Buyer.** Platform, DevEx, or security lead at a 50-500 engineer company
running Claude Code, Codex, OpenCode, or Cursor. The job is to control AI spend
and data exposure without changing how engineers work.

**Architecture.**

```text
harness (Claude Code / Codex / OpenCode / Cursor / Gemini CLI)
   |
   |  base URL swap, or native hook
   v
sieve gateway (localhost)
   |-- detect + compress (deterministic, code-aware)
   |-- policy: budget, redact, allow/deny
   |-- recovery store (SQLite, retention, encryption)
   |-- receipts + metrics
   |
   v
model provider
```

- **Proxy first.** One base-URL swap works for every harness. This is the only
  scalable integration.
- **MCP second.** Recovery and manual tools inside the agent.
- **Native adapters third.** Only the top three, only for hooks the proxy cannot
  see.
- **Port to Go or Rust for the single binary.** Streaming, Windows, and a
  one-command install are table stakes. Keep Python as the reference engine and
  eval harness.

**Differentiation.**

| Caveman | Sieve |
|---|---|
| Broad consumer tool | Narrow team tool |
| 30+ agents, six rocks | One gateway, one job |
| Model routing, cloud account | Local-only, no account, no routing |
| Compression ratio | Task-success proof and audit |
| "Every original recoverable" | "Every drop is receipted, redacted, and reversible" |

The product is not "we compress more." It is "we prove it did not hurt, and we
show you what was dropped." Caveman's own honest-numbers page admits the
quality proof is thin. That is the opening.

**Business model.** Open-source core (Apache-2.0) for adoption. Paid team layer:
policy, SSO, audit export, retention, dashboard, support. Per seat or per repo.
Later, an on-prem gateway for regulated teams.

**Non-goals.** Memory, RAG/retrieval, embeddings, allocator training, model
routing, output voice, browser, chat UI. Archive them under `research/`. Do not
ship them in the default install.

## 7. Scope of improvement, in order

### P0: make it true (this week)

- One spelling: Sieve. Add `LICENSE` (Apache-2.0). Rename the PyPI package to
  `getsieve` (verified available). Add `SECURITY.md`.
- Add retention, cleanup, and redaction for `~/.sieve/originals`. Encrypt at
  rest or make it opt-in.
- Remove the research surfaces from the default install. Move them to
  `research/`. One README, one product doc, one archived research doc.
- Replace "92.2% saved" with "estimated tokens, not provider bills." Separate
  compress, query, and read stats.
- Fix daemon auto-start: bundle the binary, use an absolute path, wait longer,
  add a lock file, and test on Windows. Add `sieve uninstall` and `sieve clean`.
- Add a 60-second demo: install, run a noisy test, show the ref, recover the
  byte.

### P1: make it universal (2-4 weeks)

- `sieve proxy` with OpenAI, Anthropic, and Gemini adapters.
- Profiles for Claude Code, Codex, OpenCode, Gemini CLI, and Cursor.
- Recovery over MCP and a `sieve expand` CLI.
- Installer: `uvx`, `pipx`, or a single binary. One command, dry-run,
  uninstall.

### P2: make it provable (4-8 weeks)

- Twenty-plus tasks on two real repositories, three reps, pinned model, patches
  and tests.
- Report success, input/output/cache tokens, cost per solved task, and latency.
- Publish raw traces. Make the eval reproducible.
- Emit a context receipt per session: what was dropped, why, the ref, and the
  token delta.

### P3: make it a business (8-12 weeks)

- Team dashboard, policy, audit, SSO, and retention.
- Five design partners and a pricing test.
- Target: 100 external installs, 20 weekly active repos, five teams asking to
  pay.

## 8. Metrics and kill criteria

- **North star:** cost per solved task, not tokens saved.
- **Guardrail:** task-success delta at most one or two points.
- **Adoption:** install to first compression at least 60%; weekly active repos;
  harness mix.
- **Kill:** if a 20-task benchmark shows more than 2% success loss or no cost win
  after cache, stop. If 100 installs produce fewer than 10 weekly active repos,
  the distribution is wrong.

## 9. What I would delete this week

- The retrieval, MCP query/read, allocator, embeddings, and memory surfaces from
  the default product path.
- The 92.2% headline.
- The six-rocks envy. You need one rock.
- The generated sample repository from the package.
- Half the docs. Keep one README, one `PRODUCT.md`, and one archived
  `RESEARCH.md`.

## 10. The recruiter's close

The founder signal is strong: you ship, you write honest notes, and you
understand the problem. The product signal is not there yet. The gap is not
talent or effort. It is focus, proof, and distribution.

If you want a YC application, it is one sentence and one number: "We cut
coding-agent context cost by X% with no task-success loss, provable in your CI,
on any harness." Then show the receipt.

What is the one thing you will delete this week? If you cannot answer that, you
are still in research mode.
