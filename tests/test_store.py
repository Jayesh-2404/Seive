from sieve.store import OriginalStore


def test_store_preserves_crlf_and_unicode(tmp_path) -> None:
    store = OriginalStore(tmp_path)
    text = "ERROR boom\r\nINFO caf\u00e9\r\n"
    ref = store.put(text)
    assert store.get(ref) == text


def test_store_line_slice_is_one_based(tmp_path) -> None:
    store = OriginalStore(tmp_path)
    text = "one\r\ntwo\r\nthree\r\n"
    ref = store.put(text)
    assert store.get(ref, 2, 3) == "two\nthree"

def test_cli_original_writes_exact_bytes(tmp_path, monkeypatch, capsysbinary) -> None:
    import sieve.cli as cli
    from sieve.store import OriginalStore

    store = OriginalStore(tmp_path)
    text = "a\r\nb\r\n"
    ref = store.put(text)
    monkeypatch.setattr(cli, "STORE", store)
    assert cli.main(["original", ref]) == 0
    assert capsysbinary.readouterr().out == text.encode("utf-8")
