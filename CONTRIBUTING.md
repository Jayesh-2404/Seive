# Contributing

Sieve is a local context gateway for coding agents. The product lane is
compression, recovery, policy, and proof. Memory, RAG, embeddings, model
routing, and output voice are out of scope.

## Setup

```sh
python -m venv .venv
.venv/Scripts/activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -e ".[dev]"
python -m pytest -q
python -m ruff check sieve tests
```

## Pull requests

- Keep the change small and focused. One concern per pull request.
- Add or update a test for any behaviour change.
- Run `pytest` and `ruff` before opening the pull request.
- Do not add a dependency unless the standard library or an existing
  dependency cannot do the job.
- Do not add a public claim without a reproducible measurement.
- Update `CHANGELOG.md` for user-visible changes.

## Commit messages

Use a short imperative subject, optionally with a conventional prefix
(`fix:`, `feat:`, `docs:`, `test:`, `chore:`). Explain the why in the body
when it is not obvious.

## License

By contributing, you agree that your contribution is licensed under the
Apache License 2.0. Sign off your commits with `git commit -s` if you can.
