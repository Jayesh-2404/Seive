"""Install the OpenCode plugin, and optionally the MCP server and commands.

The plugin is the product path: it compresses noisy shell output without the
agent choosing a tool. The MCP server is the optional repository-retrieval
surface. The installer never removes unrelated config.
"""
import json
import os
import shutil
from pathlib import Path

SCHEMA = "https://opencode.ai/config.json"
SERVER = {"type": "local", "command": ["sieve-mcp"]}
TEMPLATES = Path(__file__).with_name("templates")
PLUGIN = TEMPLATES / "opencode.js"
COMMANDS = TEMPLATES / "commands"


def _paths(config_path: str | None, commands_dir: str | None,
           plugins_dir: str | None) -> tuple[Path, Path, Path]:
    config = Path(config_path or os.getenv("OPENCODE_CONFIG")
                  or Path.home() / ".config/opencode/opencode.json")
    commands = Path(commands_dir or os.getenv("OPENCODE_COMMANDS")
                    or Path.home() / ".config/opencode/commands")
    plugins = Path(plugins_dir or os.getenv("OPENCODE_PLUGINS")
                   or Path.home() / ".config/opencode/plugins")
    return config, commands, plugins


def init(config_path: str | None = None, commands_dir: str | None = None,
         plugins_dir: str | None = None, dry_run: bool = False,
         force: bool = False, mcp: bool = False,
         commands: bool = False) -> dict:
    config, commands_path, plugins = _paths(config_path, commands_dir, plugins_dir)
    plugin_target = plugins / "sieve.js"
    if not dry_run:
        plugins.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(PLUGIN, plugin_target)

    server_added = False
    if mcp:
        data: dict = {}
        if config.exists():
            try:
                data = json.loads(config.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{config} is not valid JSON: {exc}") from exc
        data.setdefault("$schema", SCHEMA)
        servers = data.setdefault("mcp", {}).setdefault("servers", {})
        server_added = force or "sieve" not in servers
        if server_added:
            servers["sieve"] = SERVER
        if not dry_run:
            config.parent.mkdir(parents=True, exist_ok=True)
            config.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    written: list[str] = []
    if commands:
        written = [str(commands_path / path.relative_to(COMMANDS))
                   for path in COMMANDS.rglob("*.md")]
        if not dry_run:
            for source in COMMANDS.rglob("*.md"):
                target = commands_path / source.relative_to(COMMANDS)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)

    return {"plugin": str(plugin_target), "mcp_server_added": server_added,
            "commands": written, "config": str(config) if mcp else None,
            "dry_run": dry_run}
