"""Original text store and the tool event log.

Compressed text is lossy. Every original is kept here so an agent can ask for
it back. The cache lives outside the repository so a read never writes into the
project. Set SIEVE_CACHE_DIR to move it.

The stored copy is redacted for common secrets and pruned by age and size. The
model still sees the tool output; redaction protects the local store, not the
agent's context.
"""
import hashlib
import json
import os
import re
import threading
import time
from pathlib import Path

from .redact import redact_text

REF_RE = re.compile(r"^[0-9a-f]{16}$")
_LOCK = threading.Lock()
DEFAULT_RETENTION_DAYS = 7
DEFAULT_MAX_BYTES = 512 * 1024 * 1024


def cache_root() -> Path:
    return Path(os.getenv("SIEVE_CACHE_DIR", str(Path.home() / ".sieve")))


def _env_int(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError:
        return default
    return value if value >= 0 else default


def _secure_dir(path: Path) -> None:
    try:
        os.chmod(path, 0o700)
    except OSError:
        pass


def _secure_file(path: Path) -> None:
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


class OriginalStore:
    def __init__(self, root: Path | None = None, *, redact: bool = True,
                 retention_days: int | None = None,
                 max_bytes: int | None = None) -> None:
        self.base = root or cache_root()
        self.root = self.base / "originals"
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        _secure_dir(self.base)
        _secure_dir(self.root)
        self.redact = redact
        self.retention_days = (
            _env_int("SIEVE_RETENTION_DAYS", DEFAULT_RETENTION_DAYS)
            if retention_days is None else retention_days)
        self.max_bytes = (
            _env_int("SIEVE_STORE_MAX_BYTES", DEFAULT_MAX_BYTES)
            if max_bytes is None else max_bytes)
        self._writes = 0

    def put(self, text: str) -> str:
        if self.redact:
            text = redact_text(text)
        ref = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        path = self.root / f"{ref}.txt"
        # Always rewrite. A stale file from an older version can otherwise
        # keep the wrong newline translation under the same content hash.
        # newline="" keeps CRLF byte-for-byte on Windows.
        path.write_text(text, encoding="utf-8", newline="")
        _secure_file(path)
        self._writes += 1
        if self._writes % 25 == 0:
            self.prune(keep=ref)
        return ref

    def get(self, ref: str, start_line: int | None = None,
            end_line: int | None = None) -> str:
        if not REF_RE.match(ref):
            raise ValueError("invalid ref")
        path = self.root / f"{ref}.txt"
        if not path.exists():
            raise KeyError(ref)
        # Path.read_text has no newline parameter; open with newline=""
        # so a recovered CRLF file stays byte-for-byte identical.
        with path.open("r", encoding="utf-8", newline="") as handle:
            text = handle.read()
        if start_line is None and end_line is None:
            return text
        lines = text.splitlines()
        start = max(1, start_line or 1) - 1
        end = min(len(lines), end_line or len(lines))
        return "\n".join(lines[start:end])

    def _files(self) -> list[Path]:
        return [path for path in self.root.glob("*.txt") if path.is_file()]

    def prune(self, days: int | None = None, max_bytes: int | None = None,
              keep: str | None = None) -> dict:
        """Delete old originals and enforce the size cap.

        `keep` is the ref that must survive, even when it is the only file over
        the cap. `days=0` deletes anything older than the current second.
        """
        days = self.retention_days if days is None else days
        max_bytes = self.max_bytes if max_bytes is None else max_bytes
        now = time.time()
        removed = 0
        freed = 0

        entries: list[tuple[float, int, Path]] = []
        for path in self._files():
            try:
                stat = path.stat()
            except OSError:
                continue
            entries.append((stat.st_mtime, stat.st_size, path))
        entries.sort(key=lambda item: item[0])

        for mtime, size, path in entries:
            if keep and path.stem == keep:
                continue
            if days >= 0 and now - mtime > days * 86400:
                try:
                    path.unlink()
                except OSError:
                    continue
                removed += 1
                freed += size

        remaining: list[tuple[float, int, Path]] = []
        total = 0
        for path in self._files():
            try:
                stat = path.stat()
            except OSError:
                continue
            remaining.append((stat.st_mtime, stat.st_size, path))
            total += stat.st_size
        remaining.sort(key=lambda item: item[0])

        for _, size, path in remaining:
            if total <= max_bytes:
                break
            if keep and path.stem == keep:
                continue
            try:
                path.unlink()
            except OSError:
                continue
            removed += 1
            freed += size
            total -= size

        return {"removed": removed, "freed": freed,
                "remaining": len(self._files()), "bytes": total}

    def purge(self) -> dict:
        removed = 0
        freed = 0
        for path in self._files():
            try:
                size = path.stat().st_size
                path.unlink()
            except OSError:
                continue
            removed += 1
            freed += size
        return {"removed": removed, "freed": freed, "remaining": 0, "bytes": 0}


STORE = OriginalStore()


def log_event(tool: str, before: int, after: int, kind: str = "",
              ref: str | None = None) -> None:
    path = cache_root() / "events.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    _secure_dir(path.parent)
    record = {
        "ts": round(time.time(), 3),
        "tool": tool,
        "kind": kind,
        "before": before,
        "after": after,
        "saved": max(0, before - after),
        "ref": ref,
    }
    with _LOCK:
        path.touch(mode=0o600, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")
        _secure_file(path)


def event_stats(tool: str | None = None) -> dict:
    path = cache_root() / "events.jsonl"
    if not path.exists():
        return {"calls": 0, "before": 0, "after": 0, "saved": 0,
                "saved_pct": 0.0, "by_tool": {}}
    total_before = 0
    total_after = 0
    calls = 0
    by_tool: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        name = record.get("tool", "?")
        if tool is not None and name != tool:
            continue
        calls += 1
        before = int(record.get("before", 0))
        after = int(record.get("after", 0))
        total_before += before
        total_after += after
        bucket = by_tool.setdefault(name, {"calls": 0, "before": 0,
                                           "after": 0, "saved": 0})
        bucket["calls"] += 1
        bucket["before"] += before
        bucket["after"] += after
        bucket["saved"] += max(0, before - after)
    saved = total_before - total_after
    return {
        "calls": calls,
        "before": total_before,
        "after": total_after,
        "saved": saved,
        "saved_pct": round(100 * saved / total_before, 1) if total_before else 0.0,
        "by_tool": by_tool,
    }
