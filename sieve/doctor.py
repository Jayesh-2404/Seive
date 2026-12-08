"""Environment checks for `sieve doctor`.

The command answers one question: will this install work on this machine?
It never starts the daemon, never sends data anywhere, and never changes the
store.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

from . import __version__
from .store import STORE, cache_root

MIN_PYTHON = (3, 11)
STORE_WARN_BYTES = STORE.max_bytes
DAEMON_URL = os.getenv("SIEVE_DAEMON_URL", "http://127.0.0.1:43117")


def _check(name: str, ok: bool, detail: str, level: str = "error") -> dict:
    return {"name": name, "ok": ok, "level": level, "detail": detail}


def _writable(path: Path) -> tuple[bool, str]:
    try:
        path.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path, prefix=".doctor-", delete=True) as handle:
            handle.write(b"ok")
        return True, str(path)
    except OSError as exc:
        return False, f"{path}: {exc}"


def _daemon() -> tuple[bool, str, str]:
    try:
        with urllib.request.urlopen(DAEMON_URL + "/health", timeout=0.5) as response:
            body = json.loads(response.read().decode("utf-8"))
        if body.get("app") == "sieve":
            version = str(body.get("version", ""))
            return True, f"{DAEMON_URL} ({version or '?'})", version
        return False, f"{DAEMON_URL} answered, but not Sieve", ""
    except Exception as exc:
        return False, f"{DAEMON_URL}: {exc}", ""


def _store_size(path: Path) -> int:
    total = 0
    if path.exists():
        for item in path.rglob("*"):
            if item.is_file():
                total += item.stat().st_size
    return total


def _plugin() -> tuple[bool, str]:
    path = Path.home() / ".config" / "opencode" / "plugins" / "sieve.js"
    return path.exists(), str(path)


def checks() -> list[dict]:
    root = cache_root()
    originals = root / "originals"
    results = [
        _check("python", sys.version_info >= MIN_PYTHON,
               f"{sys.version.split()[0]} (need >= 3.11)"),
        _check("package", True, f"sieve {__version__}"),
    ]

    ok, detail = _writable(root)
    results.append(_check("cache", ok, detail))
    ok, detail = _writable(originals)
    results.append(_check("originals", ok, detail))

    size = _store_size(originals)
    results.append(_check("store-size", size <= STORE_WARN_BYTES,
                          f"{size} bytes (warn at {STORE_WARN_BYTES})", level="warn"))

    ok, detail, version = _daemon()
    results.append(_check("daemon", ok, detail, level="warn"))
    if ok and version and version != __version__:
        results.append(_check("daemon-version", False,
                              f"daemon {version}, package {__version__}; restart it",
                              level="warn"))

    ok, detail = _plugin()
    results.append(_check("opencode-plugin", ok, detail, level="warn"))

    binary = shutil.which("sieve")
    results.append(_check("sieve-on-path", bool(binary),
                          binary or "not found; use `python -m sieve`", level="warn"))
    return results


def report() -> dict:
    items = checks()
    errors = [item for item in items if not item["ok"] and item["level"] == "error"]
    warnings = [item for item in items if not item["ok"] and item["level"] == "warn"]
    return {"ok": not errors, "errors": len(errors),
            "warnings": len(warnings), "checks": items}
