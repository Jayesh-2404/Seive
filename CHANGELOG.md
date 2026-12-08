# Changelog

All notable changes to this project are documented here. The format follows
Keep a Changelog, and the project uses semantic versioning.

## [Unreleased]

## [0.8.0] - 2026-12-08

### Added

- Experimental `sieve proxy` for Anthropic Messages and OpenAI Chat/Responses,
  with streaming pass-through and fail-open tool-result compression.

### Changed

- `httpx` is now a runtime dependency for the proxy.

## [0.7.0] - 2026-12-08

### Added

- Project governance: license, security policy, contribution guide, and code of
  conduct.
- Product strategy and twelve-week execution plan in `docs/PRODUCT.md` and
  `docs/PLAN.md`.
- `sieve doctor` for checking Python, cache permissions, daemon health, the
  OpenCode plugin, and the original store size.
- Secret redaction for the stored copy, seven-day retention, a 512 MiB store
  cap, and `sieve clean` for pruning on demand.
- `sieve uninstall` for removing the OpenCode plugin, MCP server, and command
  templates without touching unrelated config.

### Changed

- The distribution is now `getsieve`; the CLI remains `sieve`.
- `sieve stats` reports compression calls only by default. Use `--all` to
  include the research query/read calls. Token counts are estimates, not
  provider bills.
- Research modules moved under `sieve/research/`. The product path stays in the
  top-level `sieve` package.
- The v0.5 research docs moved to `docs/ARCHIVE/`. Current docs are
  `README.md`, `docs/PRODUCT.md`, and `docs/PLAN.md`.
- The project is moving from an OpenCode-only plugin to a harness-agnostic
  context gateway. The current release remains OpenCode-only.

### Fixed

- OpenCode plugin daemon auto-start now tries `sieve`, `python -m sieve`, and
  `py -3 -m sieve`, uses a start lock, waits up to 10 seconds, and writes
  daemon output to `~/.sieve/daemon.log`.

## [0.6.0] - 2026-11-28

### Added

- Automatic shell-output compression for OpenCode.
- Local daemon, original store, recovery by ref, and savings stats.

[Unreleased]: https://github.com/Jayesh-2404/Seive/compare/v0.8.0...HEAD
[0.8.0]: https://github.com/Jayesh-2404/Seive/releases/tag/v0.8.0
[0.7.0]: https://github.com/Jayesh-2404/Seive/releases/tag/v0.7.0
[0.6.0]: https://github.com/Jayesh-2404/Seive/releases/tag/v0.6.0
