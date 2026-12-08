# Sieve: the 12-week execution plan

Status: 2026-12-08
Owner: Jayesh
Companion: `docs/PRODUCT.md` (strategy). This document is the execution sequence.

> No plan is perfect. This one is designed to fail fast and cheaply if the
> thesis is wrong. Every phase ends with a gate. A failed gate changes the plan,
> not the deadline.

## 0. Assumptions

- One full-time founder, six days a week, six to eight deep-work hours a day.
  If you have 20 hours a week, double the calendar and keep the order.
- Budget: under $1,000 for the twelve weeks. API benchmark runs, a domain, and
  design-partner calls. No paid ads.
- Keep the Python codebase for the first eight weeks. No rewrite before the
  benchmark proves demand.
- Windows is the primary development machine. macOS and Linux are covered by CI
  and a clean-VM smoke test.
- The product lane is compression and context control. Memory, RAG, and model
  routing stay archived.
- Agents may help with research, tests, and drafts. Architecture, security
  review, and final claims stay with you.

## 1. The bet

If Sieve can prove, on hard tasks and real repositories, that it cuts
coding-agent cost by at least 25% with no task-success loss, on any harness,
then teams will pay for the control plane that produces that proof.

If it cannot, the product should not exist as a company. It can remain a useful
open-source tool, a research artifact, or a portfolio piece. That is a valid
outcome, but it is a different plan.

The bet is not "better compression." Caveman already has more compressors. The
bet is **proof + policy + code-awareness**, delivered through a universal
gateway.

## 2. Definition of success

By the end of week 12:

- A public `v1.0.0` with a license, a working install, an uninstall, and one
  canonical README.
- Three harness integrations that work in a clean environment: OpenCode,
  Claude Code, and Codex. Cursor and Gemini CLI work through the proxy.
- A published benchmark: 20 tasks, two real repositories, three repetitions,
  pinned model, hidden tests, raw traces.
- Task-success delta of at least -2 points. Cost reduction of at least 25% with
  prompt caching included.
- 100 external installs, 20 weekly active repositories, five design partners,
  and three teams willing to pay.
- A security review: redaction, retention, permissions, threat model, and no
  raw secrets in the store.
- A YC-ready one-pager and a 90-second demo.

If those numbers are not there, the plan still succeeds if it produces a clear,
evidence-based decision to narrow, pivot, or stop.

## 3. What we build, and what we do not

**One sentence.** Sieve is the local context gateway for coding agents. It cuts
what the model reads, keeps every original recoverable, and proves the answer
did not change.

**Buyer.** Platform, DevEx, or security lead at a 50-500 engineer company
running coding agents.

**Non-goals for the twelve weeks.**

- Memory, RAG, embeddings, allocator training.
- Model routing, output voice, browser, chat UI.
- A hosted cloud service.
- Thirty adapters before three work.
- A Go rewrite before the Python proxy is validated.

## 4. Target architecture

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

**Components.**

- **Core:** detector, compressor registry, tokenizer, recovery store, receipts.
- **Gateway:** proxy, provider adapters, policy, redaction.
- **Adapters:** MCP, OpenCode, Claude Code, Codex, Cursor, Gemini CLI.
- **Proof:** benchmark harness, task sets, reports.
- **CLI:** `init`, `doctor`, `proxy`, `stats`, `expand`, `clean`,
  `uninstall`.

**Repository layout.**

```text
sieve/
  core/
    compress.py        detector and compressors
    store.py           originals, receipts, events
    tokenizer.py
    models.py
  gateway/
    proxy.py
    providers/
      anthropic.py
      openai.py
      gemini.py
    policy.py
    redact.py
  adapters/
    mcp.py
    opencode/
    claude/
    codex/
  proof/
    bench.py
    tasks/
    report.py
  cli/
    main.py
  research/            archived: index, retrieval, embeddings,
                       allocator, memory, composer, read, parse
  templates/
  tests/
docs/
  PRODUCT.md
  PLAN.md
  BENCHMARKS.md
  SECURITY.md
  DECISIONS.md
  ARCHIVE/
```

**Migration map.**

| Current file | New home | Action |
|---|---|---|
| `sieve/compress.py` | `sieve/core/compress.py` | Keep, split detector and registry |
| `sieve/store.py` | `sieve/core/store.py` | Keep, add receipts and retention |
| `sieve/tokenizer.py` | `sieve/core/tokenizer.py` | Keep |
| `sieve/models.py` | `sieve/core/models.py` | Keep |
| `sieve/daemon.py` | `sieve/gateway/daemon.py` | Keep until the proxy replaces it |
| `sieve/install.py` | `sieve/adapters/install.py` | Rewrite for multi-harness |
| `sieve/templates/opencode.js` | `sieve/adapters/opencode/plugin.js` | Keep, version it |
| `sieve/server/mcp.py` | `sieve/adapters/mcp.py` | Keep |
| `sieve/index.py`, `discover.py`, `read.py`, `composer.py`, `allocator.py`, `embeddings.py`, `memory.py`, `summarize.py`, `parse/`, `retrieval/` | `sieve/research/` | Archive, keep `read.py` as a code-aware compressor candidate |
| `sieve/http_server.py` | `sieve/research/http_server.py` | Archive |
| `sieve/cli.py` | `sieve/cli/main.py` | Rewrite for the new commands |

Do not delete the research code. It is evidence of work and a source for the
code-aware compressor. Move it, label it, and remove it from the default
install.

## 5. The sequence

1. **Truth (week 0).** Make the current product honest, installable, secure, and
   small.
2. **Universal (weeks 1-2).** One proxy, three harnesses, one install.
3. **Proof (weeks 3-4).** A benchmark that can kill the product.
4. **Team (weeks 5-6).** Receipts, policy, dashboard, design partners.
5. **Launch (weeks 7-8).** v1.0 and distribution.
6. **Business (weeks 9-12).** Paid pilots and a decision.

Why this order: distribution without proof is noise. Proof without a universal
door is a science project. A team layer without users is fiction.

## 6. Week-by-week

### Week 0: Truth

**Goal.** A clean `v0.7.0` that a stranger can install and trust.

**Ship.**

- Rename the product to Sieve everywhere. One spelling. Rename the folder with
  a temporary name on Windows if needed.
- Add `LICENSE` (Apache-2.0), `SECURITY.md`, `CHANGELOG.md`,
  `CONTRIBUTING.md`, and `CODE_OF_CONDUCT.md`.
- Restructure the repository into `core/`, `gateway/`, `adapters/`,
  `proof/`, `cli/`, and `research/`. Update imports. All tests pass.
- Rename the PyPI package to `getsieve` (verified available; `sieve` and
  `sieve-context` are taken). Keep the CLI as `sieve`.
- `pipx install .` works on a clean machine. `sieve --version` and
  `sieve doctor` work.
- Fix daemon auto-start: absolute binary path, lock file, longer health retry,
  Windows test. If the daemon cannot start, compress directly or fail open with
  a clear message.
- Add redaction for common secrets, a seven-day retention default, a 512 MiB
  store cap, `sieve clean`, and `sieve uninstall`.
- Split stats: `compress`, `query`, and `read` are separate. Remove
  research calls from the product headline.
- Consolidate docs: one README, one `PRODUCT.md`, one `PLAN.md`, one
  `BENCHMARKS.md`, one `SECURITY.md`, and `docs/ARCHIVE/` for the rest.
- Cut every claim that is not measured. "Estimated tokens, not provider bills."
- Tag `v0.7.0`. Record a 60-second demo GIF.

**Prove.**

- Twenty consecutive OpenCode sessions with zero daemon failures.
- `pytest`, `ruff`, and the CI matrix green on Windows, macOS, and Linux.
- `sieve expand` returns byte-exact originals for CRLF, Unicode, and large
  logs.
- A test log with fake secrets produces zero raw secrets in the store.

**Gate.** A clean Windows VM installs and compresses in under five minutes,
with no daemon failures.

**Fallback.** If the restructure takes more than two days, keep the current
package layout and only add the `research/` boundary. Do not let file moves
delay the release.

### Week 1: Proxy MVP

**Goal.** One local proxy that compresses tool output for OpenAI Chat and
Anthropic Messages.

**Ship.**

- `sieve proxy` on `127.0.0.1:8787`.
- Anthropic Messages and OpenAI Chat Completions adapters.
- Streaming pass-through, fail-open on any error, request-size limit, health
  endpoint.
- Compress tool results in the request body. Store originals. Add a recovery
  footer with a ref.
- `sieve wrap opencode` and `sieve wrap claude` write config with a backup.
- Integration tests with mock providers: streaming, errors, large bodies,
  gzip, and malformed JSON.
- Latency benchmark.

**Prove.**

- OpenCode and Claude Code complete a real task through the proxy.
- Compression happens, and `sieve expand` recovers the exact bytes.
- p95 proxy overhead is under 100 ms, excluding model time.
- No dropped streams and no crashes.

**Gate.** Two harnesses, ten real sessions, zero crashes.

**Fallback.** If streaming is hard, ship non-streaming first and document it.
Add streaming in week 2. Do not fake it.

### Week 2: Proxy hardening and the third harness

**Goal.** Make the proxy boring and cover Codex.

**Ship.**

- OpenAI Responses adapter for Codex.
- Gemini adapter if time allows; otherwise document Gemini as proxy-only.
- `sieve init` detects installed harnesses and writes configs with backups.
- `sieve doctor` checks Python, binary, proxy, store permissions, and disk.
- MCP recovery server and `sieve expand`.
- Install scripts for PowerShell and bash. `pipx` and `uvx` paths.
- CI matrix with proxy smoke tests on three operating systems.
- Tag `v0.8.0`.

**Prove.**

- Three harnesses complete tasks through the proxy.
- Fifty sessions, crash-free rate above 99%.
- Fail-open test: kill the proxy mid-request; the agent still gets a response.
- p95 overhead under 100 ms.

**Gate.** Three harnesses, fifty sessions, no P0 bugs.

**Fallback.** Ship two harnesses plus a generic environment-variable proxy.
Codex can use the OpenAI Chat path if Responses is not ready.

### Week 3: Benchmark build

**Goal.** A reproducible benchmark that can kill the product.

**Ship.**

- `proof/` harness: task runner, container isolation, hidden tests, token and
  cost capture.
- Two repositories: one Python (FastAPI or Django), one TypeScript (Express or
  Next.js). Real code, real tests, moderate size.
- Twenty tasks: ten per repository, five bug fixes and five features, taken
  from real issues. Each has hidden tests.
- Baseline and Sieve arms. Three repetitions. Pinned model. Pre-registered
  metrics.
- Raw artifacts per run: patch, test output, transcript, usage, cost.
- A smoke task that runs end-to-end for under $5.

**Prove.**

- The harness runs unattended and produces complete artifacts.
- The gold patch never leaks into the prompt or the repository.
- Two external reviewers or independent agents confirm the tasks are solvable.

**Gate.** The benchmark runs end-to-end, unattended, with complete artifacts.

**Fallback.** Use a SWE-bench Verified subset for Python and a small TypeScript
repository. Cut to ten tasks total. Do not cut the repetitions or the hidden
tests.

### Week 4: Benchmark run and report

**Goal.** The number that decides the company.

**Ship.**

- Run twenty tasks times two arms times three repetitions, with retries.
- Analysis: success delta, cost per solved task, cache read/write impact,
  latency, and per-repository results.
- `docs/BENCHMARKS.md`: methodology, results, threats, negative results.
- Fix the top three compression failures. Add automated fidelity checks.
- Tag `v0.9.0`.

**Prove.**

- Success delta at least -2 points.
- Cost reduction at least 25% with prompt caching included.
- Recovery success 100%.
- No secret leaks in the benchmark corpus.

**Gate.** If the numbers fail, do not launch. Fix the compressor, narrow the
scope, or pivot.

**Fallback.** Narrow to logs and test output only. If that still fails, pivot to
"Context CI": sell the proof harness, not the gateway.

### Week 5: Receipts and dashboard

**Goal.** Make the proof visible to a buyer.

**Ship.**

- Receipt schema and SQLite storage. One receipt per compressed call.
- Local dashboard: overview, sessions, receipts, benchmark results.
- `sieve stats --json` and CSV export.
- Redaction report and retention controls.
- A receipt view that shows what was kept, what was dropped, the ref, and the
  token delta.

**Prove.**

- Five users can see their savings and open a receipt.
- The dashboard loads in under one second.
- Receipt totals match the actual token counts.
- No raw secrets are visible anywhere in the UI or the store.

**Gate.** A design partner can answer "what did Sieve drop from this session?"
in under a minute.

**Fallback.** CLI-only receipts plus JSON export. Skip the UI until a partner
asks for it.

### Week 6: Policy and design partners

**Goal.** Learn whether teams will pay.

**Ship.**

- `sieve.yaml`: per-tool budgets, redaction rules, retention, allow/deny
  providers, per-repository overrides.
- Team onboarding guide.
- Five design partners recruited and onboarded.
- Ten user interviews with platform, DevEx, or security leads.
- Pricing questions: "Would you pay $15 per seat per month? If not, why?"
- A case-study draft with real numbers.

**Prove.**

- Five partners run at least ten sessions a week.
- Three partners say they would pay, or sign a letter of intent.
- The top three feature requests fit the lane.

**Gate.** Three willingness-to-pay signals. If not, revisit the buyer before
building more.

**Fallback.** Target individual developers with a $10-per-month pro plan, or
keep the tool open source and seek sponsorship. Do not build enterprise
features on a hunch.

### Week 7: Launch prep

**Goal.** A launch that survives Hacker News.

**Ship.**

- One-page website: install, demo, benchmark, pricing, security.
- 90-second demo video or GIF.
- README polish, issue templates, contribution guide, code of conduct.
- Security review: threat model, redaction tests, permissions, retention.
- Privacy policy: local-only, no telemetry by default.
- Marketplace submissions: MCP registry, Claude Code, OpenCode, Codex, Cursor.
- `v1.0.0-rc`.

**Prove.**

- Clean install on Windows, macOS, and Linux.
- Ten external beta users.
- No P0 bugs.
- The benchmark report is public and reproducible.

**Gate.** Ten beta users, zero crashes, benchmark published.

**Fallback.** Delay the launch one week. Never launch with a broken install or
an unverifiable number.

### Week 8: Launch

**Goal.** Distribution.

**Ship.**

- `v1.0.0`.
- Show HN, an X thread with charts, Reddit posts, agent newsletters, and
  Discord communities.
- Daily triage. Hotfix releases.
- Benchmark chart and one case study.
- A 60-second "try it now" path.

**Prove.**

- 100 installs.
- 20 weekly active repositories.
- Five design partners.
- Activation rate at least 60%.
- Crash-free sessions above 99%.

**Gate.** 100 installs and 20 weekly active repositories.

**Fallback.** If Hacker News flops, do twenty live demos in agent communities.
Distribution is the bottleneck, not the product. Keep shipping weekly.

### Week 9: Paid pilot

**Goal.** First revenue.

**Ship.**

- Pricing page and billing. Stripe or simple invoices.
- Team plan: policy, dashboard, audit export, retention.
- SSO only if a partner requires it.
- Three paid pilots or letters of intent.

**Prove.**

- Three teams pay or sign an LOI.
- At least one team renews after the first month.
- The sales conversation is under thirty minutes.

**Gate.** Revenue above zero or three LOIs.

**Fallback.** Run a paid on-prem pilot or consulting engagement. Revenue is
evidence; a logo is not.

### Week 10: Team features and retention

**Goal.** Keep the teams that came.

**Ship.**

- Team dashboard, audit export, retention controls, policy templates.
- Opt-in weekly email report.
- Two case studies.
- A public roadmap with the next three items.

**Prove.**

- Five teams active weekly.
- Three teams renew or expand.
- Support load is under two hours a day.

**Gate.** Five weekly active teams.

**Fallback.** Focus on an individual pro plan and keep the team layer manual.

### Week 11: Scale or narrow

**Goal.** Decide where to double down.

**Ship.**

- Analyze harness mix, task types, savings, failures, and support tickets.
- Double down on the top two harnesses and the top two content types.
- Cut the rest from the default install.
- A one-page "next wedge" memo.

**Prove.**

- One metric is growing week over week: installs, active repos, or revenue.
- The top two content types account for most of the savings.
- The support burden is sustainable.

**Gate.** A clear next wedge with evidence.

**Fallback.** Narrow to one harness and one content type. A small, sharp product
beats a broad, shallow one.

### Week 12: Decide

**Goal.** Continue, raise, or stop.

**Ship.**

- YC application or investor one-pager.
- A 90-second demo.
- A public retrospective: what worked, what failed, what changed.
- A decision log entry with the next twelve weeks.

**Prove.**

- The metrics meet the gates: benchmark holds, five design partners, three
  paying teams, 100 installs, 20 weekly active repositories.
- At least one customer would be upset if the product disappeared.

**Gate.** Continue if the benchmark holds and three teams pay or commit. Pivot
if the proof holds but distribution does not. Stop if the proof fails.

**Fallback.** Keep Sieve as an open-source tool and a portfolio project. That is
a legitimate outcome. Do not fake traction.

## 7. The benchmark: the most important work

The benchmark is the product's spine. If it is weak, every other asset is
marketing. Treat it like a research paper with a pre-registered protocol.

**Repositories.**

- One Python repository with a real test suite, 5k-20k lines.
- One TypeScript repository with a real test suite, 5k-20k lines.
- Pin the commit. Vendor the repository into the harness or clone it at a pinned
  SHA.

**Tasks.**

- Ten per repository: five bug fixes, five features.
- Taken from real issues or written in the same style.
- Each task has hidden tests that fail before the patch and pass after.
- No task is solvable by a one-line obvious edit.
- Prompts are the issue text plus the repository context. No hints, no gold
  patch, no test names that reveal the fix.

**Arms.**

- Baseline: the harness with no Sieve.
- Treatment: the same harness with Sieve's proxy and recovery.
- Same model, same version, same temperature, same tools, same time limit.
- Three repetitions per task per arm. Randomize the order.

**Metrics.**

- Task success: all hidden tests pass.
- Partial success: fraction of tests passing.
- Input tokens, output tokens, reasoning tokens.
- Cache read and cache write tokens.
- Cost per task and cost per solved task, using a pinned price table.
- Wall-clock time.
- Tool calls and recovery calls.
- Crash rate.

**Procedure.**

1. Pre-register the task set, the metrics, and the success threshold in a
   commit before running.
2. Build a clean container per run. Reset the repository to the pinned commit.
3. Run the baseline and treatment arms with the same prompt and model.
4. Capture the full transcript, patch, test output, and usage.
5. Score with the hidden tests, not by reading the answer.
6. Run three repetitions. Report per-repository results, not a pooled mean.
7. Publish the raw artifacts and the analysis script.

**Statistics.**

- Paired per-task deltas.
- Bootstrap 95% confidence intervals.
- Report medians and means.
- Report failures and timeouts, not only successes.
- Do not claim significance from three runs without intervals.

**Fidelity checks.**

- Before compression, extract must-keep tokens: error lines, stack traces,
  file paths, numbers, identifiers, URLs, and test names.
- After compression, verify they are present or explicitly recoverable.
- If the check fails, fail open or add the missing lines.
- Add adversarial tests: secrets, ANSI escapes, Unicode, huge lines, nested
  JSON, binary data.

**Cost.**

- Budget $300-$600 for the final run.
- Use a cheap model for smoke tests.
- Use an API key with known pricing for the final benchmark. Subscription quota
  is not a cost measurement.
- Log every request and every retry.

**Kill criteria.**

- Success delta below -2 points: fix or narrow.
- Cost reduction below 25% after cache: fix or narrow.
- Recovery below 100%: stop and fix the store.
- Any secret leak: stop and fix redaction.

## 8. Distribution

**Channels, in order.**

1. GitHub and the README. The install command and the benchmark chart are the
   landing page.
2. MCP registry and agent marketplaces: Claude Code, OpenCode, Codex, Cursor.
3. Hacker News Show HN, X, Reddit, and agent newsletters.
4. Design-partner communities and Discord.
5. Conference talks and podcasts after the first case study.

**Assets.**

- A 90-second demo: noisy failing test, compression, fix, recovery, receipt.
- A benchmark chart: cost per solved task, baseline vs Sieve.
- A one-page case study with a real team and real numbers.
- A "try it in 60 seconds" path with no signup.

**Rules.**

- No paid ads before the benchmark and the first ten users.
- No launch before the install is boring.
- No claim without a trace or a receipt.
- Respond to every issue within 24 hours during launch week.

## 9. Business validation

**Pricing hypothesis.**

- Free: local, unlimited, community support.
- Team: $15 per seat per month, or $1,000 per team per month, with policy,
  SSO, audit, retention, and a dashboard.
- Enterprise: on-prem, custom.

**Design partners.**

- Five teams, free for three months.
- Requirements: one supported harness, ten sessions a week, a weekly feedback
  call, and permission to use anonymized numbers.
- Ask for money at the end of the pilot. A polite "we would pay" is not
  evidence; an invoice is.

**YC narrative.**

- Problem: coding agents burn context on noise, and teams cannot control cost or
  prove quality.
- Solution: a local gateway that compresses, recovers, and proves.
- Why now: agents are everywhere, context is the bottleneck, harnesses ship
  generic compaction but not cross-harness policy and proof.
- Traction: installs, active repositories, design partners, revenue.
- Moat: code-aware compressors, receipts, and integrations.
- Ask: funding to build the Go gateway and the team layer.

## 10. Metrics and gates

| Metric | Target | Source |
|---|---:|---|
| Install to first compression | ≥ 60% | local receipt, opt-in |
| Weekly active repositories | 20 by week 8 | receipts |
| Task-success delta | ≥ -2 points | benchmark |
| Cost reduction with cache | ≥ 25% | benchmark |
| Crash-free sessions | ≥ 99% | proxy logs |
| Proxy p95 overhead | < 100 ms | latency test |
| Design partners | 5 by week 6 | calls |
| Paying teams | 3 by week 9 | invoices |
| Support load | < 2 hours/day | calendar |

**Gates.**

- End of week 0: clean install, no daemon failures.
- End of week 2: three harnesses, fifty sessions.
- End of week 4: benchmark passes or the plan changes.
- End of week 6: three willingness-to-pay signals.
- End of week 8: 100 installs, 20 weekly active repositories.
- End of week 12: three paying teams or a clear pivot.

**Weekly review, every Friday.**

- What shipped? Demo it in two minutes.
- What did the benchmark say?
- What did users say?
- What did we delete?
- What is next week's bottleneck?
- Update `docs/DECISIONS.md` and the metrics.

## 11. Risks and mitigations

| Risk | Likelihood | Impact | Mitigation | Trigger |
|---|---|---|---|---|
| Benchmark shows quality loss | Medium | Fatal | Fidelity checks, fail-open, narrow to logs/tests | Success delta < -2 |
| Cache erases savings | Medium | High | Measure cost, not tokens; cache-safe transforms | Cost reduction < 25% |
| Caveman adds audit/policy | Medium | High | Move fast; focus on code-aware + proof; on-prem | Their release notes |
| Harness APIs change | High | Medium | Proxy-first; CI smoke tests; version pins | Broken integration |
| Secret leak from originals | Low | Fatal | Redaction, retention, encryption, permissions | Any leak |
| Install fails on Windows | Medium | High | Clean-VM test, bundled binary, CI matrix | First-run failure |
| Solo founder burnout | Medium | High | Weekly scope, cut list, one bottleneck per day | Two missed weeks |
| No users after launch | Medium | High | Twenty demos, community distribution, narrow | < 10 weekly active |
| Name/PyPI conflict | High | Low | Rename package early | Install confusion |

## 12. Cadence, budget, and tools

**Weekly rhythm.**

- Monday: pick the one bottleneck. Write the acceptance test.
- Tuesday to Thursday: build, test, measure.
- Friday: demo, metrics, user calls, decision log, next week's plan.
- Saturday: buffer or deep work on the benchmark.
- Sunday: off.

**Daily rhythm.**

- Three hours of deep work on the week's bottleneck.
- Two hours of build and test.
- One hour of users and distribution.
- Thirty minutes of notes and decisions.

**Budget.**

- API benchmark: $300-$600.
- Domain: $20.
- Design partners: free.
- Total: under $1,000.
- No paid ads, no expensive tools, no contractors before revenue.

**Tools.**

- Python 3.12, pytest, ruff, mypy.
- httpx, Starlette, uvicorn.
- SQLite, tiktoken.
- Docker for benchmark isolation.
- GitHub Actions for the CI matrix.
- hyperfine for latency.
- respx or pytest-httpserver for proxy tests.
- pip-audit and bandit for security.

**Using agents without creating slop.**

- Agents do research, task generation, test writing, doc drafts, and issue
  triage.
- You own architecture, security, final claims, and user calls.
- Every agent output gets a review and a test.
- No agent writes a public claim without a trace or a receipt.
- Keep a decision log; do not let agents relitigate decisions.

## 13. What not to do

- Do not add memory, RAG, embeddings, or an allocator.
- Do not build thirty adapters before three work.
- Do not rewrite in Go before the Python proxy is validated.
- Do not launch before the benchmark.
- Do not market compression ratio.
- Do not call estimated tokens "saved dollars."
- Do not add a doc for every idea. Keep the canonical set.
- Do not accept a feature request that violates the lane.
- Do not fake traction for YC. The benchmark and the invoices are the story.
- Do not work on two bottlenecks at once.

## 14. Day 1 checklist

- [ ] Freeze features. No new functionality until week 0 ships.
- [ ] Rename the product to Sieve everywhere. One spelling.
- [ ] Add `LICENSE` (Apache-2.0), `SECURITY.md`, `CHANGELOG.md`,
      `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`.
- [ ] Create `docs/PLAN.md` and `docs/DECISIONS.md`.
- [ ] Move research code into `sieve/research/`. Update imports.
- [ ] Move the OpenCode plugin into `sieve/adapters/opencode/`.
- [ ] Rename the PyPI package to `getsieve` (available). Keep the CLI as `sieve`.
- [ ] Add `sieve doctor` and `sieve uninstall`.
- [ ] Fix daemon auto-start with an absolute path, a lock file, and a longer
      retry.
- [ ] Add redaction, retention, and `sieve clean`.
- [ ] Split stats into compress, query, and read.
- [ ] Delete the 92.2% headline and every unmeasured claim.
- [ ] Run the tests on Windows. Tag `v0.7.0`.
- [ ] Record a 60-second demo GIF.
- [ ] Schedule five user interviews for week 1.

## 15. Definition of done

At the end of week 12, the project has:

- A public `v1.0.0` with a license, an install, an uninstall, and one README.
- Three working harness integrations and a generic proxy.
- A reproducible benchmark with 20 tasks, two repositories, three
  repetitions, raw traces, and a public report.
- A task-success delta of at least -2 points and a cost reduction of at least
  25% with cache.
- 100 installs, 20 weekly active repositories, five design partners, and three
  teams willing to pay.
- A security review and a clean store.
- A YC-ready one-pager, a 90-second demo, and a decision log.

If the numbers are not there, the project has a clear, evidence-based decision
to narrow, pivot, or stop. That is also a successful outcome.

## Appendix A: Benchmark task template

```yaml
id: py-auth-001
repo: fastapi-realworld
commit: <sha>
type: bug_fix
prompt: |
  Users with expired tokens get a 500 instead of a 401. Fix the auth
  dependency so expired tokens return 401 with the standard error body.
hidden_tests:
  - tests/test_auth.py::test_expired_token_returns_401
  - tests/test_auth.py::test_valid_token_still_works
time_limit_minutes: 20
```

## Appendix B: Receipt schema

```json
{
  "session_id": "ses_...",
  "harness": "claude-code",
  "model": "claude-sonnet-5.5",
  "tool": "shell",
  "command": "pytest -q",
  "before_tokens": 12725,
  "after_tokens": 800,
  "saved_tokens": 11925,
  "ref": "4f9c2a1b7d3e5f60",
  "kind": "test",
  "kept": ["FAILED tests/test_auth.py::test_login"],
  "dropped": {"passing_lines": 1900, "duplicate_lines": 60},
  "fidelity": "pass",
  "redactions": 0,
  "timestamp": "2026-12-08T10:00:00Z"
}
```

## Appendix C: Launch checklist

- [ ] Clean install on Windows, macOS, Linux.
- [ ] Three harnesses tested end-to-end.
- [ ] Benchmark report public and reproducible.
- [ ] Security review and privacy policy.
- [ ] 90-second demo and 60-second quickstart.
- [ ] Marketplace submissions.
- [ ] Ten beta users with no P0 bugs.
- [ ] Support rotation for launch week.
- [ ] Rollback plan for a bad release.
- [ ] Metrics dashboard live.

## Appendix D: Weekly review template

```text
Week:
Shipped:
Demo:
Benchmark:
Users:
Deleted:
Next bottleneck:
Gate status:
Decision:
```
