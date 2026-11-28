# Optional: repository-retrieval MCP

This is the v0.5 research surface, not the default install. The product path is
the automatic compression plugin; see the [root README](../../README.md).

To try the retrieval MCP:

1. Install the retrieval extras:

   ```sh
   pip install -e ".[retrieval]"
   ```

2. Copy `opencode.json` to the project root, or merge its `mcp.servers.sieve`
   entry into your config.

3. Copy `commands/` to `~/.config/opencode/commands/` if you want the
   `/sieve` workflow commands.

The server exposes index, query, read, compress, original, symbol, stats,
memory and summarize. It is useful for evaluating the retrieval engine. It is
not required for automatic shell-output compression.
