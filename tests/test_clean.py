import json

from sieve import cli
from sieve.store import OriginalStore


def test_clean_all_json(tmp_path, monkeypatch, capsys) -> None:
    store = OriginalStore(tmp_path)
    store.put("one")
    store.put("two")
    monkeypatch.setattr(cli, "STORE", store)
    code = cli.main(["clean", "--all", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["removed"] == 2
    assert payload["remaining"] == 0
