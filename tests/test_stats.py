import json

from sieve import cli
from sieve.store import event_stats, log_event


def _events(tmp_path, monkeypatch):
    monkeypatch.setenv("SIEVE_CACHE_DIR", str(tmp_path))
    log_event("compress", 100, 10, ref="a")
    log_event("query", 100, 50)


def test_event_stats_filters_by_tool(tmp_path, monkeypatch) -> None:
    _events(tmp_path, monkeypatch)
    assert event_stats("compress")["calls"] == 1
    assert event_stats()["calls"] == 2


def test_cli_stats_defaults_to_compress(tmp_path, monkeypatch, capsys) -> None:
    _events(tmp_path, monkeypatch)
    code = cli.main(["stats", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["calls"] == 1
    assert set(payload["by_tool"]) == {"compress"}


def test_cli_stats_all_includes_research(tmp_path, monkeypatch, capsys) -> None:
    _events(tmp_path, monkeypatch)
    code = cli.main(["stats", "--all", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["calls"] == 2
    assert {"compress", "query"} <= set(payload["by_tool"])
