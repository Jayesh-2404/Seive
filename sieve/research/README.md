# Research archive

This package holds the v0.5 research surfaces: repository indexing, retrieval,
the budget allocator, local embeddings, conversation memory, and the extractive
summarizer. They are kept as evidence and as inputs for the code-aware
compressor. They are not the product path.

The product path is:

- `sieve.compress` and `sieve.store` for compression and recovery
- `sieve.daemon` for the local compression daemon
- `sieve.install` and `sieve.templates` for the OpenCode adapter
- `sieve.cli` for the command line

Do not add new features here. If a research module earns a place in the
product, move it out and give it a product test.
