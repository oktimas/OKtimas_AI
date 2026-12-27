r"""Append-only hash chain for new audit entries.

Existing plain JSONL lines are never rewritten. Every new entry carries
``prev_hash`` (the last chained hash, or "" at chain start) and ``hash``:
sha256 over ts/act/d with sorted keys, matching audit_viewer's verifier.
``prev_hash`` is checked as a separate link by the verifier.
Cross-process appends are serialized with a small lock file.
"""
from __future__ import annotations

import json
import os
import re
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

DEFAULT_AUDIT = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\brain\safety_audit.jsonl")
_SECRET = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)


def redact(text: Any) -> str:
    """Mask credential-shaped values in a free-text audit detail."""
    return _SECRET.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(text))


def digest(body: dict[str, Any]) -> str:
    """Canonical hash used by both writer and viewer (no custom separators)."""
    import hashlib
    return hashlib.sha256(
        json.dumps(body, sort_keys=True).encode("utf-8")
    ).hexdigest()


@contextmanager
def _exclusive(path: Path) -> Iterator[None]:
    """Best-effort inter-process lock; never touches the audit file itself."""
    lock = Path(str(path) + ".chain.lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open("a+b") as fh:
        if fh.tell() == 0:
            fh.write(b"\0")
            fh.flush()
        fh.seek(0)
        acquired = False
        for _ in range(200):
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
                break
            except OSError:
                time.sleep(0.02)
        try:
            if not acquired:
                raise OSError("audit chain lock unavailable")
            yield
        finally:
            if acquired:
                try:
                    if os.name == "nt":
                        import msvcrt
                        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        import fcntl
                        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
                except OSError:
                    pass


def _last_chained_hash(path: Path) -> str:
    """Return the last chained hash in the file, or "" for a new chain."""
    if not path.is_file():
        return ""
    with path.open("rb") as fh:
        try:
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
        except OSError:
            return ""
        block = 8192
        tail = ""
        while size > 0:
            read_size = min(block, size)
            size -= read_size
            fh.seek(size)
            tail = fh.read(read_size).decode("utf-8", errors="replace") + tail
            lines = tail.splitlines()
            for line in reversed(lines):
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict) and "hash" in row and "prev_hash" in row:
                    return str(row["hash"])
            if tail.count("\n") >= 2:
                break
    return ""


def append(act: str, detail: Any = "", path: Any = None,
           ts: str | None = None) -> dict[str, Any]:
    """Append one chained entry; existing history stays byte-for-byte intact."""
    target = Path(path) if path else DEFAULT_AUDIT
    stamp = str(ts or datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    with _exclusive(target):
        prev = _last_chained_hash(target)
        body = {
            "ts": stamp,
            "act": str(act)[:80],
            "d": redact(detail)[:160],
            "prev_hash": prev,
        }
        payload = {k: v for k, v in body.items() if k != "prev_hash"}
        entry = dict(body, hash=digest(payload))
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def verify(entries: list[dict]) -> dict[str, Any]:
    """Verify chained entries and report plain entries left untouched."""
    indexed = [i for i, row in enumerate(entries)
               if isinstance(row, dict) and "prev_hash" in row and "hash" in row]
    if not indexed:
        return {
            "ok": True, "mode": "plain", "verified": None,
            "note": "no hash fields in visible window; chain not claimed",
        }

    first, last = indexed[0], indexed[-1]
    plain_before = first
    plain_after = len(entries) - 1 - last
    chained = [entries[i] for i in indexed]
    prev = str(chained[0].get("prev_hash", ""))
    mismatches: list[int] = []
    for offset, entry in enumerate(chained):
        body = {k: v for k, v in entry.items() if k not in ("hash", "prev_hash")}
        if entry.get("hash") != digest(body) or (
            offset > 0 and entry.get("prev_hash") != prev
        ):
            mismatches.append(indexed[offset])
        prev = str(entry.get("hash", ""))

    mode = "mixed" if plain_before or plain_after else "hash-chain"
    note = ""
    if plain_before:
        note = f"{plain_before} older plain entries precede the chain and were not rewritten"
    if plain_after:
        note = (note + "; " if note else "") + (
            f"{plain_after} plain entries appear after chained entries; chain continuity broken")
    return {
        "ok": not mismatches and plain_after == 0,
        "mode": mode,
        "verified": len(chained),
        "plain_before": plain_before,
        "plain_after": plain_after,
        "mismatches": mismatches,
        "note": note,
    }
