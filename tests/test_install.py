import json

from sieve.install import init


def test_init_installs_the_plugin_and_leaves_config_alone(tmp_path) -> None:
    config = tmp_path / "opencode.json"
    config.write_text(json.dumps({
        "mcp": {"servers": {"browse": {"type": "local", "command": ["x"]}}}
    }), encoding="utf-8")
    result = init(config, tmp_path / "commands", tmp_path / "plugins")
    assert (tmp_path / "plugins" / "sieve.js").exists()
    assert result["mcp_server_added"] is False
    assert not (tmp_path / "commands").exists()
    data = json.loads(config.read_text(encoding="utf-8"))
    assert data["mcp"]["servers"]["browse"]["command"] == ["x"]


def test_init_can_add_the_mcp_server_and_commands(tmp_path) -> None:
    config = tmp_path / "opencode.json"
    result = init(config, tmp_path / "commands", tmp_path / "plugins",
                  mcp=True, commands=True)
    data = json.loads(config.read_text(encoding="utf-8"))
    assert data["mcp"]["servers"]["sieve"]["command"] == ["sieve-mcp"]
    assert (tmp_path / "commands" / "sieve.md").exists()
    assert (tmp_path / "commands" / "sieve" / "query.md").exists()
    assert result["mcp_server_added"] is True


def test_init_dry_run_writes_nothing(tmp_path) -> None:
    config = tmp_path / "opencode.json"
    result = init(config, tmp_path / "commands", tmp_path / "plugins",
                  dry_run=True, mcp=True, commands=True)
    assert result["dry_run"] is True
    assert not config.exists()
    assert not (tmp_path / "plugins").exists()
    assert not (tmp_path / "commands").exists()
