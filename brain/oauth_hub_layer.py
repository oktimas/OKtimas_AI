# -*- coding: utf-8 -*-
r"""OAuth Hub Layer — native stdlib port of Nango-style integration patterns.

Upstream: NangoHQ/nango — Elastic License 2.0 (ELv2) for some components;
check verbatim license in ``external/oauth_hub/LICENSE_nango.txt`` with
``ORIGIN.md``. This module ports only the *local connection-registry pattern*
(connection metadata, provider config shape, token-metadata redaction, sync
status tracking). No Nango server, no network, no real OAuth flows.

Reconstruction 2026-11-30, repo #84. Never raises.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
from typing import Any

_VERSION = "1.0.0"
_UPSTREAM = "NangoHQ/nango"
_LICENSE = "ELv2 (pattern port; no upstream code copied)"

_BASE = os.environ.get(
    "OKTIMAS_OAUTH_HUB_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_STATE = os.path.join(_BASE, "oauth_hub_state.json")
_AUDIT = os.path.join(_BASE, "oauth_hub_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret|refresh|client_secret|access_token)"
    r"[\"'\s:=]+[A-Za-z0-9._\-]{6,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
_ALLOWED_STATUS = {"active", "disabled", "revoked", "expired", "pending"}
_MAX_CONNECTIONS = 500


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _append(path: str, row: dict[str, Any]) -> None:
    os.makedirs(_BASE, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _audit(act: str, detail: Any = "") -> None:
    try:
        body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
        body["hash"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        _append(_AUDIT, body)
    except OSError:
        pass


def _load() -> dict[str, Any]:
    try:
        with open(_STATE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            data.setdefault("connections", {})
            data.setdefault("providers", {})
            return data
    except (OSError, ValueError):
        pass
    return {"connections": {}, "providers": {}}


def _save(state: dict[str, Any]) -> None:
    os.makedirs(_BASE, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".oauth_", dir=_BASE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, _STATE)
    finally:
        if os.path.exists(tmp):
            try: os.unlink(tmp)
            except OSError: pass


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _name(value: Any, field: str = "name") -> str:
    s = str(value or "").strip()
    if not s or len(s) > 120:
        raise ValueError(f"{field} must be 1-120 chars")
    if _URL_RE.match(s) or ".." in s or "/" in s or "\\" in s:
        raise ValueError(f"{field} has invalid characters")
    return s


def _meta(value: Any) -> dict[str, Any]:
    if value is None:
        value = {}
    if isinstance(value, str):
        value = json.loads(str(value)[:20000]) if value.strip() else {}
    if not isinstance(value, dict):
        raise ValueError("metadata must be a JSON object")
    out = {}
    for k, v in list(value.items())[:50]:
        key = str(k)[:80]
        if any(x in key.lower() for x in ("token", "secret", "password", "key")):
            out[key] = "***MASKED***"
        else:
            out[key] = _redact(v)[:300]
    return out


def provider_add(name: str, auth_type: str = "oauth2", scopes: Any = None,
                 confirm: str = "") -> dict[str, Any]:
    if confirm != "CONFIRM":
        return _err("provider_add", "confirm must be 'CONFIRM'")
    n = _name(name, "provider")
    at = str(auth_type or "oauth2").strip().lower()[:40]
    sc = scopes if isinstance(scopes, list) else [s.strip() for s in str(scopes or "").split(",") if s.strip()]
    sc = [str(s)[:120] for s in sc[:50]]
    state = _load()
    state["providers"][n] = {"name": n, "auth_type": at, "scopes": sc, "updated": _stamp()}
    _save(state)
    _audit("provider_add", n)
    return _ok("provider_add", provider=state["providers"][n])


def provider_list(limit: int = 50) -> dict[str, Any]:
    state = _load()
    rows = list(state["providers"].values())
    rows.sort(key=lambda r: r.get("name", ""))
    lim = max(1, min(int(limit), 200))
    return _ok("provider_list", providers=rows[:lim], count=len(rows))


def connect(provider: str, connection_id: str, status: str = "pending",
            metadata: Any = None, confirm: str = "") -> dict[str, Any]:
    if confirm != "CONFIRM":
        return _err("connect", "confirm must be 'CONFIRM'")
    prov = _name(provider, "provider")
    cid = _name(connection_id, "connection_id")
    st = str(status or "pending").lower().strip()
    if st not in _ALLOWED_STATUS:
        raise ValueError(f"status must be one of {sorted(_ALLOWED_STATUS)}")
    state = _load()
    if len(state["connections"]) >= _MAX_CONNECTIONS and cid not in state["connections"]:
        raise ValueError("max connections reached")
    row = {"provider": prov, "connection_id": cid, "status": st,
           "metadata": _meta(metadata), "created": state["connections"].get(cid, {}).get("created", _stamp()),
           "updated": _stamp()}
    state["connections"][cid] = row
    _save(state)
    _audit("connect", f"{prov}:{cid}:{st}")
    return _ok("connect", connection=row)


def set_status(connection_id: str, status: str, confirm: str = "") -> dict[str, Any]:
    if confirm != "CONFIRM":
        return _err("set_status", "confirm must be 'CONFIRM'")
    cid = _name(connection_id, "connection_id")
    st = str(status or "").lower().strip()
    if st not in _ALLOWED_STATUS:
        raise ValueError(f"status must be one of {sorted(_ALLOWED_STATUS)}")
    state = _load()
    if cid not in state["connections"]:
        return _err("set_status", "connection not found")
    state["connections"][cid]["status"] = st
    state["connections"][cid]["updated"] = _stamp()
    _save(state)
    _audit("set_status", f"{cid}:{st}")
    return _ok("set_status", connection=state["connections"][cid])


def disconnect(connection_id: str, confirm: str = "") -> dict[str, Any]:
    if confirm != "CONFIRM":
        return _err("disconnect", "confirm must be 'CONFIRM'")
    cid = _name(connection_id, "connection_id")
    state = _load()
    row = state["connections"].pop(cid, None)
    if row is None:
        return _err("disconnect", "connection not found")
    _save(state)
    _audit("disconnect", cid)
    return _ok("disconnect", removed=cid)


def list_connections(provider: str = "", status: str = "", limit: int = 50) -> dict[str, Any]:
    state = _load()
    rows = list(state["connections"].values())
    if provider:
        rows = [r for r in rows if r.get("provider") == provider]
    if status:
        rows = [r for r in rows if r.get("status") == status]
    rows.sort(key=lambda r: (r.get("provider", ""), r.get("connection_id", "")))
    lim = max(1, min(int(limit), 200))
    return _ok("list_connections", connections=rows[:lim], count=len(rows))


def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try: rows.append(json.loads(line))
                    except ValueError: pass
    except OSError: pass
    return _ok("events", events=rows[-limit:], count=min(len(rows), limit))


def stats() -> dict[str, Any]:
    s = _load()
    return _ok("stats", version=_VERSION, upstream=_UPSTREAM, license=_LICENSE,
               providers=len(s["providers"]), connections=len(s["connections"]))


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    for p in (_STATE, _AUDIT):
        try: os.unlink(p)
        except OSError: pass
    _audit("clean", "state+audit reset")
    return _ok("clean", cleaned=True)


def tool_oauth_hub(op: str = "check", provider: str = "", connection_id: str = "",
                   auth_type: str = "oauth2", scopes: Any = None,
                   status: str = "", metadata: Any = None,
                   limit: int = 50, confirm: str = "") -> dict[str, Any]:
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM, license=_LICENSE)
        if op in ("provider_add", "add_provider"):
            return provider_add(provider, auth_type, scopes, confirm)
        if op in ("provider_list", "providers"):
            return provider_list(limit)
        if op in ("connect", "add_connection"):
            return connect(provider, connection_id, status or "pending", metadata, confirm)
        if op in ("set_status", "status"):
            return set_status(connection_id, status or "pending", confirm)
        if op in ("disconnect", "remove_connection"):
            return disconnect(connection_id, confirm)
        if op in ("list", "list_connections", "connections"):
            return list_connections(provider, status if status in _ALLOWED_STATUS else "", limit)
        if op in ("events", "audit"): return events(limit)
        if op == "stats": return stats()
        if op == "clean": return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_oauth_hub_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in (
        "provider","connection_id","auth_type","scopes","status","metadata","limit","confirm")}
    if "limit" in kwargs:
        try: kwargs["limit"] = int(kwargs["limit"])
        except ValueError: return _redact("invalid limit")
    return json.dumps(tool_oauth_hub(op=op, **kwargs), ensure_ascii=False)


__all__ = ["tool_oauth_hub", "handle_oauth_hub_command", "provider_add",
           "provider_list", "connect", "set_status", "disconnect",
           "list_connections", "events", "stats", "clean", "VERSION"]
VERSION = _VERSION
