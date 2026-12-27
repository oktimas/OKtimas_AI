"""Cross-process locks and session claims for OKTIMAS shared state (Stage 0).

Problem measured on 2026-12-16/17: several agent sessions write the same files
(`brain/data/empire_specs.json`, list ids, ledgers) and silently overwrite each
other.  Two primitives fix that, both local-first and dependency-free:

    with file_lock("brain/data/empire_specs.json", timeout=30):
        ...read, mutate, atomic write...

    claim("650v11", "session-a", ttl_hours=12)   -> ok / conflict
    release("650v11", "session-a")               -> only the owner may release
    claims()                                     -> live + expired entries

The lock is advisory (msvcrt on Windows, no-op elsewhere) and bounded: after
`timeout` seconds the caller gets `acquired=False` and decides what to do —
it never hangs forever.  Claims are a convention on top of the lock so two
sessions cannot process the same user list id.

Registry entry: `platform_claim(action=status|claim|release|check, ...)`.
"""
from __future__ import annotations

import json
import os
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List

__all__ = ["file_lock", "claim", "release", "claims", "claims_path",
           "tool_platform_claim"]

ROOT = Path(__file__).resolve().parents[1]
CLAIMS_FILE = ROOT / "brain" / "data" / "_session_claims.json"
DEFAULT_TTL_HOURS = 12.0


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _utc(ts: str) -> datetime:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return _now() - timedelta(days=3650)


@contextmanager
def file_lock(target: str | Path, timeout: float = 10.0) -> Iterator[bool]:
    """Advisory exclusive lock for one target path (a `.lock` sibling file).

    Yields True when the lock was acquired, False on timeout / unsupported OS.
    Files are still written with `os.replace`, so a False result degrades to the
    old best-effort behaviour instead of raising.
    """
    lock_path = str(target) + ".lock"
    fh = None
    acquired = False
    try:
        os.makedirs(os.path.dirname(lock_path) or ".", exist_ok=True)
        fh = open(lock_path, "a+b")
        try:
            import msvcrt  # Windows only
            deadline = time.monotonic() + max(0.0, float(timeout))
            while True:
                try:
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                    acquired = True
                    break
                except OSError:
                    if time.monotonic() >= deadline:
                        break
                    time.sleep(0.05)
        except ImportError:
            acquired = True  # no advisory locking available: do not block work
        yield acquired
    finally:
        if fh is not None:
            if acquired:
                try:
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                except Exception:
                    pass
            try:
                fh.close()
            except Exception:
                pass


def claims_path() -> Path:
    return CLAIMS_FILE


def _load_claims() -> Dict[str, Dict[str, Any]]:
    try:
        data = json.loads(CLAIMS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def _save_claims(data: Dict[str, Dict[str, Any]]) -> None:
    CLAIMS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = CLAIMS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, CLAIMS_FILE)


def _live(data: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out = {}
    for key, entry in data.items():
        if _utc(str(entry.get("expires_at", ""))) > _now():
            out[key] = entry
    return out


def claim(list_id: str, owner: str, ttl_hours: float = DEFAULT_TTL_HOURS,
          note: str = "") -> Dict[str, Any]:
    """Claim a user-list id for this session. Conflict = another live owner."""
    key = str(list_id or "").strip()
    who = str(owner or "").strip()
    if not key or not who:
        return {"ok": False, "error": "list_id and owner are required"}
    with file_lock(CLAIMS_FILE, timeout=15.0):
        data = _live(_load_claims())
        existing = data.get(key)
        if existing and existing.get("owner") != who:
            return {"ok": False, "conflict": True, "list_id": key,
                    "owner": existing.get("owner"),
                    "expires_at": existing.get("expires_at"),
                    "hint": "use another list id or wait for expiry"}
        expires = (_now() + timedelta(hours=max(0.1, float(ttl_hours)))).isoformat(timespec="seconds")
        data[key] = {"owner": who, "claimed_at": _now().isoformat(timespec="seconds"),
                     "expires_at": expires, "note": str(note)[:200],
                     "pid": os.getpid()}
        _save_claims(data)
    return {"ok": True, "list_id": key, "owner": who, "expires_at": expires}


def release(list_id: str, owner: str) -> Dict[str, Any]:
    key = str(list_id or "").strip()
    who = str(owner or "").strip()
    with file_lock(CLAIMS_FILE, timeout=15.0):
        data = _load_claims()
        existing = data.get(key)
        if not existing:
            return {"ok": True, "released": False, "reason": "no such claim"}
        if existing.get("owner") != who:
            return {"ok": False, "error": "only the owner can release",
                    "owner": existing.get("owner")}
        data.pop(key, None)
        _save_claims(data)
    return {"ok": True, "released": True, "list_id": key}


def claims(include_expired: bool = False) -> Dict[str, Any]:
    with file_lock(CLAIMS_FILE, timeout=15.0):
        data = _load_claims()
    if not include_expired:
        data = _live(data)
    entries: List[Dict[str, Any]] = []
    for key, entry in sorted(data.items()):
        row = {"list_id": key, **entry}
        row["expired"] = _utc(str(entry.get("expires_at", ""))) <= _now()
        entries.append(row)
    return {"ok": True, "count": len(entries), "claims": entries,
            "file": str(CLAIMS_FILE)}


def tool_platform_claim(action: str = "status", list_id: str = "",
                        owner: str = "session", ttl_hours: float = DEFAULT_TTL_HOURS,
                        note: str = "", include_expired: bool = False) -> Dict[str, Any]:
    """Registry entry: status | check | claim | release."""
    act = str(action or "status").strip().lower()
    if act in ("status", "list", "claims"):
        return claims(include_expired=include_expired)
    if act == "check":
        live = {c["list_id"]: c for c in claims()["claims"]}
        entry = live.get(str(list_id))
        return {"ok": True, "list_id": list_id, "claimed": bool(entry),
                "entry": entry or {}}
    if act == "claim":
        return claim(list_id, owner, ttl_hours, note)
    if act == "release":
        return release(list_id, owner)
    return {"ok": False, "error": "action: status | check | claim | release"}
