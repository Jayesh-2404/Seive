import json

from sieve.cli import main
from sieve.doctor import report


def test_report_has_core_checks(tmp_path, monkeypatch):
    monkeypatch.setenv("SIEVE_CACHE_DIR", str(tmp_path))
    data = report()
    names = {item["name"] for item in data["checks"]}
    assert {"python", "package", "cache", "originals", "daemon"} <= names
    assert data["ok"] is True


def test_cli_json(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SIEVE_CACHE_DIR", str(tmp_path))
    code = main(["doctor", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["ok"] is True
    assert payload["checks"]
