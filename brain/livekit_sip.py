# -*- coding: utf-8 -*-
r"""LiveKit SIP Layer — native stdlib port of livekit/sip patterns.

Upstream: https://github.com/livekit/sip (Apache-2.0, LICENSE.txt verbatim in
``external/livekit_sip/``).  Reconstruction 2026-11-30, repo #6 of Hassan's
87-repo list (WAVE15 tracker Group A).

Ported patterns (no SIP stack, no sockets, no network, no external packages):
  * SIP URI parsing / validation (sip: and sips:, user@host:port, params).
  * Endpoint registration with expiry (REGISTER contact binding analog).
  * Dialog state machine: INVITE -> TRYING -> RINGING -> EARLY -> ANSWERED
    -> HELD -> BYE / CANCEL, with illegal transitions rejected.
  * Codec negotiation (PCMU/PCMA/opus/G722 preferred intersection).
  * DTMF event queue, hold/mute, blind transfer, conference bridge.
  * JSONL call detail records + append-only redacted audit.

Safety: all inputs validated and length-capped, no URL/path/file access from
caller, writes confined to OKTIMAS_SIP_DIR, destructive ops confirm-gated,
dispatcher never raises.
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
_UPSTREAM = "livekit/sip"
_LICENSE = "Apache-2.0"

_BASE = os.environ.get(
    "OKTIMAS_SIP_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_STATE = os.path.join(_BASE, "livekit_sip_state.json")
_CDR = os.path.join(_BASE, "livekit_sip_cdr.jsonl")
_AUDIT = os.path.join(_BASE, "livekit_sip_audit.jsonl")

_URI_RE = re.compile(
    r"^(?P<scheme>sips?):(?://)?(?P<user>[A-Za-z0-9_.+\-]{1,64})@"
    r"(?P<host>[A-Za-z0-9][A-Za-z0-9.\-]{0,126})"
    r"(?::(?P<port>\d{2,5}))?(?:;(?P<params>[A-Za-z0-9=;._\-]{1,128}))?$"
)
_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)

_CODECS = ("opus", "pcmu", "pcma", "g722")
_STATES = ("TRYING", "RINGING", "EARLY", "ANSWERED", "HELD", "BYE", "CANCEL")
_ALLOWED = {
    "TRYING": {"RINGING", "EARLY", "ANSWERED", "CANCEL", "BYE"},
    "RINGING": {"EARLY", "ANSWERED", "CANCEL", "BYE"},
    "EARLY": {"ANSWERED", "CANCEL", "BYE"},
    "ANSWERED": {"HELD", "BYE"},
    "HELD": {"ANSWERED", "BYE"},
    "BYE": set(),
    "CANCEL": set(),
}


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _text(value: Any, limit: int = 512) -> str:
    s = str(value or "")
    if len(s) > limit:
        raise ValueError(f"input too long (max {limit})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    if ".." in s or "/" in s or "\\" in s:
        raise ValueError("path-like input rejected")
    return s


def uri_parse(uri: str) -> dict[str, Any]:
    s = _text(uri, 320)
    m = _URI_RE.match(s)
    if not m:
        raise ValueError("invalid SIP URI (expected sip:user@host[:port][;params])")
    port = int(m.group("port")) if m.group("port") else 5060
    if not (1 <= port <= 65535):
        raise ValueError("invalid port")
    return {
        "uri": s, "scheme": m.group("scheme"), "user": m.group("user"),
        "host": m.group("host"), "port": port,
        "params": m.group("params") or "",
    }


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _fresh() -> dict[str, Any]:
    return {"version": _VERSION, "endpoints": {}, "calls": {},
            "bridges": {}, "seq": 0}


def _load() -> dict[str, Any]:
    os.makedirs(_BASE, exist_ok=True)
    try:
        with open(_STATE, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        if isinstance(d, dict) and isinstance(d.get("calls"), dict):
            d.setdefault("endpoints", {})
            d.setdefault("bridges", {})
            d.setdefault("seq", 0)
            return d
    except (OSError, ValueError):
        pass
    return _fresh()


def _save(state: dict[str, Any]) -> None:
    os.makedirs(_BASE, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".lksip_", dir=_BASE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, _STATE)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _append(path: str, row: dict[str, Any]) -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _audit(act: str, detail: Any = "") -> None:
    body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
    digest = hashlib.sha256(
        json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()
    _append(_AUDIT, dict(body, hash=digest))


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _call(state: dict[str, Any], call_id: str) -> dict[str, Any]:
    if call_id not in state["calls"]:
        raise KeyError(f"call not found: {call_id}")
    return state["calls"][call_id]


def _transition(call: dict[str, Any], target: str) -> bool:
    target = target.upper()
    if target not in _STATES:
        raise ValueError("invalid state")
    current = call["state"]
    if target not in _ALLOWED.get(current, set()):
        return False
    call["state"] = target
    if target in ("BYE", "CANCEL"):
        call["ended_at"] = time.time()
    return True


def negotiate_codecs(offered: str, preferred: str = "") -> list[str]:
    wanted = [x.strip().lower() for x in preferred.split(",") if x.strip()] or list(_CODECS)
    offer = [x.strip().lower() for x in offered.split(",") if x.strip()]
    if not offer:
        raise ValueError("no codecs offered")
    unknown = [x for x in offer if x not in _CODECS]
    if unknown:
        raise ValueError("unsupported codec(s): " + ",".join(unknown))
    return [x for x in wanted if x in offer]


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
def endpoint_register(uri: str, expires: int = 3600,
                      display_name: str = "") -> dict[str, Any]:
    parsed = uri_parse(uri)
    expires = int(expires)
    if not (30 <= expires <= 86400):
        raise ValueError("expires must be 30-86400")
    display_name = _text(display_name, 128)
    state = _load()
    key = f"{parsed['user']}@{parsed['host']}:{parsed['port']}"
    existed = key in state["endpoints"]
    state["endpoints"][key] = {
        "uri": parsed["uri"], "display_name": display_name,
        "registered_at": time.time(), "expires": expires,
        "expires_at": time.time() + expires,
    }
    _save(state)
    _audit("endpoint_register", key)
    return _ok("endpoint_register", endpoint=key, registered=True,
               renewed=existed, expires=expires)


def endpoint_unregister(uri: str) -> dict[str, Any]:
    parsed = uri_parse(uri)
    key = f"{parsed['user']}@{parsed['host']}:{parsed['port']}"
    state = _load()
    removed = state["endpoints"].pop(key, None) is not None
    _save(state)
    _audit("endpoint_unregister", key)
    return _ok("endpoint_unregister", endpoint=key, removed=removed)


def endpoint_list() -> dict[str, Any]:
    state = _load()
    now = time.time()
    rows = []
    for key, ep in sorted(state["endpoints"].items()):
        rows.append({"endpoint": key, "expires_at": ep["expires_at"],
                     "active": ep["expires_at"] > now})
    return _ok("endpoint_list", endpoints=rows, count=len(rows))


# ---------------------------------------------------------------------------
# Calls / dialog state machine
# ---------------------------------------------------------------------------
def invite(caller: str, callee: str, codecs: str = "opus,pcmu,pcma",
           subject: str = "") -> dict[str, Any]:
    caller_info = uri_parse(caller)
    callee_info = uri_parse(callee)
    subject = _text(subject, 128)
    chosen = negotiate_codecs(codecs)
    if not chosen:
        raise ValueError("no common codec")
    state = _load()
    state["seq"] += 1
    call_id = hashlib.sha256(
        f"{caller}|{callee}|{state['seq']}|{time.time()}".encode("utf-8")
    ).hexdigest()[:20]
    state["calls"][call_id] = {
        "id": call_id, "caller": caller_info["uri"], "callee": callee_info["uri"],
        "state": "TRYING", "codec": chosen[0], "codecs": chosen,
        "subject": subject, "created_at": time.time(), "ended_at": 0.0,
        "dtmf": [], "muted": False, "bridge": "", "history": ["TRYING"],
    }
    _save(state)
    _audit("invite", call_id)
    return _ok("invite", call_id=call_id, state="TRYING", codec=chosen[0])


def advance(call_id: str, to: str) -> dict[str, Any]:
    call_id = _text(call_id, 64)
    state = _load()
    call = _call(state, call_id)
    if not _transition(call, to):
        return _err("advance", f"illegal transition {call['state']}->{to.upper()}")
    call["history"].append(call["state"])
    _save(state)
    _audit("advance", f"{call_id}->{call['state']}")
    return _ok("advance", call_id=call_id, state=call["state"])


def call_show(call_id: str) -> dict[str, Any]:
    call_id = _text(call_id, 64)
    call = _call(_load(), call_id)
    return _ok("call_show", call={
        "id": call["id"], "caller": call["caller"], "callee": call["callee"],
        "state": call["state"], "codec": call["codec"], "codecs": call["codecs"],
        "muted": call["muted"], "bridge": call["bridge"],
        "history": call["history"], "dtmf_count": len(call["dtmf"]),
    })


def call_list(state_filter: str = "") -> dict[str, Any]:
    state = _load()
    wanted = _text(state_filter, 32).upper()
    rows = []
    for cid, c in sorted(state["calls"].items()):
        if wanted and c["state"] != wanted:
            continue
        rows.append({"id": cid, "caller": c["caller"], "callee": c["callee"],
                     "state": c["state"], "codec": c["codec"]})
    return _ok("call_list", calls=rows, count=len(rows))


def dtmf_send(call_id: str, digits: str) -> dict[str, Any]:
    call_id = _text(call_id, 64)
    digits = _text(digits, 32)
    if not re.match(r"^[0-9*#ABCD]+$", digits, re.IGNORECASE):
        raise ValueError("invalid DTMF digits")
    state = _load()
    call = _call(state, call_id)
    if call["state"] not in ("ANSWERED", "HELD", "EARLY"):
        raise ValueError("DTMF only allowed on active dialog")
    call["dtmf"].append({"digits": digits, "at": time.time()})
    _save(state)
    _audit("dtmf_send", call_id)
    return _ok("dtmf_send", call_id=call_id, digits=digits)


def mute(call_id: str, muted: bool = True) -> dict[str, Any]:
    call_id = _text(call_id, 64)
    state = _load()
    call = _call(state, call_id)
    call["muted"] = bool(muted)
    _save(state)
    _audit("mute", f"{call_id}={bool(muted)}")
    return _ok("mute", call_id=call_id, muted=bool(muted))


def transfer(call_id: str, target: str) -> dict[str, Any]:
    call_id = _text(call_id, 64)
    target_info = uri_parse(target)
    state = _load()
    call = _call(state, call_id)
    if call["state"] not in ("ANSWERED", "HELD"):
        raise ValueError("transfer requires answered dialog")
    if not _transition(call, "BYE"):
        raise ValueError("cannot close dialog")
    call["history"].append("BYE")
    call["transfer_to"] = target_info["uri"]
    _save(state)
    _cdr(call)
    _audit("transfer", call_id)
    return _ok("transfer", call_id=call_id, target=target_info["uri"])


def _cdr(call: dict[str, Any]) -> None:
    duration = max(0.0, (call.get("ended_at") or time.time()) - call["created_at"])
    _append(_CDR, {
        "ts": _stamp(), "id": call["id"], "caller": _redact(call["caller"]),
        "callee": _redact(call["callee"]), "state": call["state"],
        "codec": call["codec"], "duration": round(duration, 3),
        "dtmf": len(call["dtmf"]),
    })


def hangup(call_id: str) -> dict[str, Any]:
    call_id = _text(call_id, 64)
    state = _load()
    call = _call(state, call_id)
    if not _transition(call, "BYE"):
        return _err("hangup", f"illegal transition {call['state']}->BYE")
    call["history"].append("BYE")
    _save(state)
    _cdr(call)
    _audit("hangup", call_id)
    return _ok("hangup", call_id=call_id, state="BYE")


def cancel(call_id: str) -> dict[str, Any]:
    call_id = _text(call_id, 64)
    state = _load()
    call = _call(state, call_id)
    if not _transition(call, "CANCEL"):
        return _err("cancel", f"illegal transition {call['state']}->CANCEL")
    call["history"].append("CANCEL")
    _save(state)
    _cdr(call)
    _audit("cancel", call_id)
    return _ok("cancel", call_id=call_id, state="CANCEL")


# ---------------------------------------------------------------------------
# Conference bridge
# ---------------------------------------------------------------------------
def bridge_create(name: str, max_legs: int = 8) -> dict[str, Any]:
    name = _text(name, 64)
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$", name):
        raise ValueError("invalid bridge name")
    max_legs = int(max_legs)
    if not (2 <= max_legs <= 64):
        raise ValueError("max_legs must be 2-64")
    state = _load()
    if name in state["bridges"]:
        return _ok("bridge_create", bridge=name, created=False)
    state["bridges"][name] = {"name": name, "legs": [], "max_legs": max_legs}
    _save(state)
    _audit("bridge_create", name)
    return _ok("bridge_create", bridge=name, created=True, max_legs=max_legs)


def bridge_add(bridge: str, call_id: str) -> dict[str, Any]:
    bridge = _text(bridge, 64)
    call_id = _text(call_id, 64)
    state = _load()
    br = state["bridges"].get(bridge)
    if not br:
        raise ValueError("bridge not found")
    call = _call(state, call_id)
    if call["state"] not in ("ANSWERED", "HELD"):
        raise ValueError("call must be answered")
    if call_id in br["legs"]:
        return _ok("bridge_add", bridge=bridge, call_id=call_id, added=False)
    if len(br["legs"]) >= br["max_legs"]:
        raise ValueError("bridge full")
    br["legs"].append(call_id)
    call["bridge"] = bridge
    _save(state)
    _audit("bridge_add", f"{bridge}/{call_id}")
    return _ok("bridge_add", bridge=bridge, call_id=call_id, added=True)


def bridge_remove(bridge: str, call_id: str) -> dict[str, Any]:
    bridge = _text(bridge, 64)
    call_id = _text(call_id, 64)
    state = _load()
    br = state["bridges"].get(bridge)
    if not br:
        raise ValueError("bridge not found")
    removed = call_id in br["legs"]
    br["legs"] = [x for x in br["legs"] if x != call_id]
    call = state["calls"].get(call_id)
    if call and call.get("bridge") == bridge:
        call["bridge"] = ""
    _save(state)
    _audit("bridge_remove", f"{bridge}/{call_id}")
    return _ok("bridge_remove", bridge=bridge, call_id=call_id, removed=removed)


def bridge_list() -> dict[str, Any]:
    state = _load()
    rows = [{"name": b["name"], "legs": b["legs"],
             "max_legs": b["max_legs"]}
            for b in sorted(state["bridges"].values(), key=lambda x: x["name"])]
    return _ok("bridge_list", bridges=rows, count=len(rows))


# ---------------------------------------------------------------------------
# Records / stats / clean / dispatcher
# ---------------------------------------------------------------------------
def records(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows: list[dict[str, Any]] = []
    try:
        with open(_CDR, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
    except OSError:
        pass
    return _ok("records", records=rows[-limit:], count=min(len(rows), limit))


def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows: list[dict[str, Any]] = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
    except OSError:
        pass
    return _ok("events", events=rows[-limit:], count=min(len(rows), limit))


def stats() -> dict[str, Any]:
    state = _load()
    return _ok("stats", version=_VERSION, upstream=_UPSTREAM, license=_LICENSE,
               endpoints=len(state["endpoints"]), calls=len(state["calls"]),
               bridges=len(state["bridges"]), codecs=list(_CODECS),
               states=list(_STATES))


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    _save(_fresh())
    _audit("clean", "state reset")
    return _ok("clean", cleaned=True)


def tool_livekit_sip(op: str = "check", uri: str = "", uri2: str = "",
                     call_id: str = "", codecs: str = "opus,pcmu,pcma",
                     subject: str = "", to: str = "", digits: str = "",
                     muted: bool = True, bridge: str = "", name: str = "",
                     expires: int = 3600, max_legs: int = 8,
                     state_filter: str = "", confirm: str = "",
                     limit: int = 20) -> dict[str, Any]:
    """LiveKit SIP dispatcher — never raises, always returns a dict."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM,
                       license=_LICENSE, codecs=list(_CODECS), states=list(_STATES))
        if op in ("uri_parse", "parse_uri"):
            return _ok("uri_parse", **uri_parse(uri))
        if op == "codecs" or op == "negotiate":
            return _ok("negotiate", codecs=negotiate_codecs(codecs))
        if op == "endpoint_register":
            return endpoint_register(uri, expires, subject)
        if op == "endpoint_unregister":
            return endpoint_unregister(uri)
        if op == "endpoint_list":
            return endpoint_list()
        if op == "invite":
            return invite(uri, uri2, codecs, subject)
        if op in ("advance", "state_set"):
            return advance(call_id, to)
        if op == "call_show":
            return call_show(call_id)
        if op == "call_list":
            return call_list(state_filter)
        if op == "dtmf":
            return dtmf_send(call_id, digits)
        if op == "mute":
            return mute(call_id, muted)
        if op == "transfer":
            return transfer(call_id, uri2 or uri)
        if op == "hangup":
            return hangup(call_id)
        if op == "cancel":
            return cancel(call_id)
        if op == "bridge_create":
            return bridge_create(name or bridge, max_legs)
        if op == "bridge_add":
            return bridge_add(bridge or name, call_id)
        if op == "bridge_remove":
            return bridge_remove(bridge or name, call_id)
        if op == "bridge_list":
            return bridge_list()
        if op in ("records", "cdr"):
            return records(limit)
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_livekit_sip_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {}
    for key, value in kv.items():
        if key == "muted":
            kwargs[key] = value.lower() in ("1", "true", "yes", "on")
        elif key in ("expires", "max_legs", "limit"):
            try:
                kwargs[key] = int(value)
            except ValueError:
                return _redact(f"invalid integer for {key}")
        else:
            kwargs[key] = value
    return json.dumps(tool_livekit_sip(op=op, **kwargs), ensure_ascii=False)


__all__ = [
    "tool_livekit_sip", "handle_livekit_sip_command", "uri_parse",
    "negotiate_codecs", "endpoint_register", "endpoint_unregister",
    "endpoint_list", "invite", "advance", "call_show", "call_list",
    "dtmf_send", "mute", "transfer", "hangup", "cancel", "bridge_create",
    "bridge_add", "bridge_remove", "bridge_list", "records", "events",
    "stats", "clean", "VERSION",
]

VERSION = _VERSION
