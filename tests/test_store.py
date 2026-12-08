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

def test_store_redacts_before_disk(tmp_path) -> None:
    store = OriginalStore(tmp_path)
    text = 'password = "hunter2hunter2"\nAKIAIOSFODNN7EXAMPLE\n'
    ref = store.put(text)
    stored = store.get(ref)
    assert "hunter2hunter2" not in stored
    assert "AKIAIOSFODNN7EXAMPLE" not in stored
    assert "[REDACTED" in stored


def test_store_prune_removes_old_originals(tmp_path) -> None:
    import os
    import time

    store = OriginalStore(tmp_path, retention_days=7)
    ref = store.put("old")
    path = store.root / f"{ref}.txt"
    old = time.time() - 8 * 86400
    os.utime(path, (old, old))
    result = store.prune()
    assert result["removed"] == 1
    assert not path.exists()


def test_store_cap_keeps_the_newest_original(tmp_path) -> None:
    import os
    import time

    store = OriginalStore(tmp_path, retention_days=3650, max_bytes=10)
    old_ref = store.put("a" * 100)
    old_path = store.root / f"{old_ref}.txt"
    old = time.time() - 100
    os.utime(old_path, (old, old))
    new_ref = store.put("b" * 100)
    result = store.prune(max_bytes=10, keep=new_ref)
    assert not old_path.exists()
    assert (store.root / f"{new_ref}.txt").exists()
    assert result["remaining"] == 1


def test_store_files_are_private_on_posix(tmp_path) -> None:
    import os
    import stat

    if os.name == "nt":
        return
    store = OriginalStore(tmp_path)
    ref = store.put("hello")
    mode = stat.S_IMODE((store.root / f"{ref}.txt").stat().st_mode)
    assert mode == 0o600
