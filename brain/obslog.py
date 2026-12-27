"""Structured, privacy-conscious event log for OKTIMAS (observability skill).

Design rules:

* JSON Lines (one object per line) so it is queryable and append-only.
* Secrets never enter the file: keys named like passwords/tokens/secrets are
  dropped, and secret-shaped values (API keys, bearer tokens, long hex/base64
  blobs, e-mail addresses) are masked inside every string.
* Callers log an EVENT + small structured fields, not whole prompts or documents.
  Long values are truncated so the log cannot become a content archive.
* A logging failure returns an error dict; it must never raise into a tool.

    log_event("tool.call", tool="kb", ok=True)
    tail(20) / health()

No third-party dependency.
"""
from __future__ import annotations

import json
import os
import re
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "oktimas_events.jsonl"
MAX_VALUE = 500
_LOCK = threading.Lock()

SENSITIVE_KEYS = {
    "password", "passwd", "pwd", "token", "access_token", "refresh_token",
    "secret", "client_secret", "api_key", "apikey", "authorization", "cookie",
    "set-cookie", "private_key", "session", "credential", "credentials",
}

_PATTERNS = [
    (re.compile(r"\b(sk-[A-Za-z0-9_\-]{12,})\b"), "sk-***"),
    (re.compile(r"\b(ghp_[A-Za-z0-9]{20,})\b"), "ghp_***"),
    (re.compile(r"\b(gho_[A-Za-z0-9]{20,})\b"), "gho_***"),
    (re.compile(r"\b(AKIA[0-9A-Z]{16})\b"), "AKIA***"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b"), "xox*-***"),
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]{12,}"), "Bearer ***"),
    (re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"), "***@***"),
    (re.compile(r"\b[0-9a-fA-F]{40,}\b"), "***hex***"),
    (re.compile(r"\b[A-Za-z0-9+/_\-]{48,}={0,2}\b"), "***token***"),
]


def redact(text: Any) -> str:
    """Mask secret-shaped values and e-mail addresses inside a string."""
    value = "" if text is None else str(text)
    for pattern, replacement in _PATTERNS:
        value = pattern.sub(replacement, value)
    if len(value) > MAX_VALUE:
        value = value[:MAX_VALUE] + "…[truncated]"
    return value


def _clean(fields: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for key, value in fields.items():
        if str(key).lower() in SENSITIVE_KEYS:
            out[str(key)] = "***"
            continue
        if isinstance(value, dict):
            out[str(key)] = _clean(value)
        elif isinstance(value, (list, tuple)):
            out[str(key)] = [redact(v) if not isinstance(v, (int, float, bool)) else v
                             for v in list(value)[:50]]
        elif isinstance(value, (int, float, bool)) or value is None:
            out[str(key)] = value
        else:
            out[str(key)] = redact(value)
    return out


def log_event(event: str, level: str = "info", **fields: Any) -> Dict[str, Any]:
    """Append one structured event. Returns the written record or an error."""
    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "event": redact(event)[:120],
        "level": redact(level)[:10],
        "event_id": uuid.uuid4().hex[:12],
        "pid": os.getpid(),
    }
    record.update(_clean(fields))
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False, sort_keys=True)
        with _LOCK:
            with open(LOG_FILE, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        return {"ok": True, "record": record, "file": str(LOG_FILE)}
    except Exception as exc:  # noqa: BLE001 - logging must not break the caller
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}


def tail(n: int = 20) -> List[Dict[str, Any]]:
    """Read the last N events (oldest first). Empty list if the log is absent."""
    n = max(1, min(int(n or 20), 500))
    if not LOG_FILE.exists():
        return []
    try:
        with _LOCK:
            lines = LOG_FILE.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return []
    out = []
    for line in lines[-n:]:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def health() -> Dict[str, Any]:
    """Cheap diagnostics: log path writable, size, event count (sampled)."""
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        writable = os.access(str(LOG_DIR), os.W_OK)
    except Exception:
        writable = False
    size = LOG_FILE.stat().st_size if LOG_FILE.exists() else 0
    return {"ok": bool(writable), "file": str(LOG_FILE), "exists": LOG_FILE.exists(),
            "writable": bool(writable), "size_bytes": size,
            "recent_events": len(tail(50))}


def tool_obslog(action: str = "health", event: str = "", level: str = "info",
                 data: str = "", limit: int = 20) -> Dict[str, Any]:
    """Registry entry: health | log <event> | tail <limit> | redact <text>."""
    act = str(action or "health").strip().lower()
    if act in ("health", "status"):
        return {"ok": True, **health()}
    if act == "log":
        try:
            payload = json.loads(data) if data else {}
            if not isinstance(payload, dict):
                return {"ok": False, "error": "data must be a JSON object"}
        except json.JSONDecodeError as exc:
            return {"ok": False, "error": "data must be JSON: %s" % exc}
        return log_event(event or "agent.event", level=level, **payload)
    if act == "tail":
        return {"ok": True, "events": tail(limit)}
    if act == "redact":
        return {"ok": True, "redacted": redact(data or event)}
    return {"ok": False, "error": "action: health | log | tail | redact"}
