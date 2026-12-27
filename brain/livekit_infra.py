# -*- coding: utf-8 -*-
r"""LiveKit Infra Layer — native stdlib port of livekit/livekit patterns.

Upstream: https://github.com/livekit/livekit (Apache-2.0, LICENSE verbatim in
``external/livekit_infra/LICENSE``).  Reconstruction 2026-11-30, repo #5 of
Hassan's 87-repo list (WAVE15 tracker Group A).

Ported patterns (no Go runtime, no network, no external packages):
  * Room registry with max participants + empty timeout.
  * Participant identity / metadata / attributes / publish+subscribe grants.
  * Track publish, simulayer rid ladder (q/h/m/f), mute, subscriptions.
  * SFU fan-out planner: picks highest simulayer at/below a bandwidth cap.
  * JWT-style access tokens (HS256 via stdlib hmac) with exp/nbf/iss/grants.
  * Append-only redacted JSONL audit of every mutating operation.

Safety: names/identities allow-listed, URL and path input rejected, all writes
confined to OKTIMAS_LIVEKIT_DIR, token secret read only from env at call time,
never persisted or logged, dispatcher never raises.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import tempfile
import time
from typing import Any

_VERSION = "1.0.0"
_UPSTREAM = "livekit/livekit"
_LICENSE = "Apache-2.0"

_BASE = os.environ.get(
    "OKTIMAS_LIVEKIT_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_STATE = os.path.join(_BASE, "livekit_infra_state.json")
_AUDIT = os.path.join(_BASE, "livekit_infra_audit.jsonl")

_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)

# Simulayer ladder (kbps) mirroring LiveKit's rid convention.
_LAYERS = {"q": 150, "h": 400, "m": 900, "f": 1800}


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _safe_text(value: Any, limit: int = 4096) -> str:
    text = str(value or "")
    if len(text) > limit:
        raise ValueError(f"input too long (max {limit})")
    if _URL_RE.match(text.strip()):
        raise ValueError("URL input rejected")
    if ".." in text or "\\" in text or "/" in text:
        raise ValueError("path-like input rejected")
    return text


def _name(value: Any, what: str = "name") -> str:
    text = str(value or "")
    if not _NAME_RE.match(text):
        raise ValueError(f"invalid {what}: use 1-64 chars [A-Za-z0-9_.-]")
    return text


def _now() -> float:
    return time.time()


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _fresh() -> dict[str, Any]:
    return {"version": _VERSION, "rooms": {}, "counters": {"events": 0}}


def _load() -> dict[str, Any]:
    os.makedirs(_BASE, exist_ok=True)
    try:
        with open(_STATE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(data.get("rooms"), dict):
            data.setdefault("counters", {"events": 0})
            return data
    except (OSError, ValueError):
        pass
    return _fresh()


def _save(state: dict[str, Any]) -> None:
    os.makedirs(_BASE, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".lk_", dir=_BASE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, _STATE)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _audit(act: str, detail: Any = "") -> None:
    """Append-only, redacted audit — original lines never rewritten."""
    try:
        os.makedirs(_BASE, exist_ok=True)
        prev = ""
        if os.path.isfile(_AUDIT):
            with open(_AUDIT, "r", encoding="utf-8") as fh:
                for line in fh:
                    if line.strip():
                        prev = line.strip()
        try:
            last = json.loads(prev).get("hash", "") if prev else ""
        except (ValueError, AttributeError):
            last = ""
        body = {"ts": _stamp(), "act": _redact(act)[:80],
                "d": _redact(detail), "prev": last}
        digest = hashlib.sha256(
            json.dumps(body, sort_keys=True).encode("utf-8")
        ).hexdigest()
        with open(_AUDIT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(dict(body, hash=digest), ensure_ascii=False) + "\n")
    except Exception:
        pass


def _ok(op: str, **extra: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(extra)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _room(state: dict[str, Any], name: str) -> dict[str, Any]:
    rooms = state["rooms"]
    if name not in rooms:
        raise KeyError(f"room not found: {name}")
    return rooms[name]


# ---------------------------------------------------------------------------
# Rooms
# ---------------------------------------------------------------------------
def room_create(name: str, max_participants: int = 10,
                empty_timeout: int = 300) -> dict[str, Any]:
    name = _name(name, "room")
    max_participants = int(max_participants)
    empty_timeout = int(empty_timeout)
    if not (1 <= max_participants <= 1000):
        raise ValueError("max_participants must be 1-1000")
    if not (0 <= empty_timeout <= 86400):
        raise ValueError("empty_timeout must be 0-86400")
    state = _load()
    if name in state["rooms"]:
        return _ok("room_create", name=name, created=False,
                   note="already exists")
    state["rooms"][name] = {
        "name": name,
        "created_at": _now(),
        "max_participants": max_participants,
        "empty_timeout": empty_timeout,
        "participants": {},
        "tracks": {},
        "subscriptions": {},
    }
    _save(state)
    _audit("room_create", name)
    return _ok("room_create", name=name, created=True,
               max_participants=max_participants, empty_timeout=empty_timeout)


def room_list() -> dict[str, Any]:
    state = _load()
    rows = []
    for name, room in sorted(state["rooms"].items()):
        rows.append({
            "name": name,
            "participants": len(room["participants"]),
            "tracks": len(room["tracks"]),
            "max_participants": room["max_participants"],
            "empty_timeout": room["empty_timeout"],
        })
    return _ok("room_list", rooms=rows, count=len(rows))


def room_show(name: str) -> dict[str, Any]:
    name = _name(name, "room")
    room = _room(_load(), name)
    return _ok("room_show", room={
        "name": name,
        "participants": sorted(room["participants"]),
        "tracks": sorted(room["tracks"]),
        "max_participants": room["max_participants"],
        "empty_timeout": room["empty_timeout"],
    })


def room_delete(name: str, confirm: str = "") -> dict[str, Any]:
    name = _name(name, "room")
    if confirm != "DELETE " + name:
        return _err("room_delete", "confirm must be 'DELETE <room>'")
    state = _load()
    _room(state, name)
    del state["rooms"][name]
    _save(state)
    _audit("room_delete", name)
    return _ok("room_delete", name=name, deleted=True)


# ---------------------------------------------------------------------------
# Participants
# ---------------------------------------------------------------------------
def participant_join(room: str, identity: str, metadata: str = "",
                     attributes: str = "", can_publish: bool = True,
                     can_subscribe: bool = True) -> dict[str, Any]:
    room_name = _name(room, "room")
    identity = _name(identity, "identity")
    metadata = _safe_text(metadata, 1024)
    attributes = _safe_text(attributes, 1024)
    state = _load()
    r = _room(state, room_name)
    if identity in r["participants"]:
        return _ok("participant_join", room=room_name, identity=identity,
                   joined=False, note="already joined")
    if len(r["participants"]) >= r["max_participants"]:
        raise ValueError("room is full")
    r["participants"][identity] = {
        "identity": identity,
        "joined_at": _now(),
        "metadata": metadata,
        "attributes": attributes,
        "can_publish": bool(can_publish),
        "can_subscribe": bool(can_subscribe),
    }
    _save(state)
    _audit("participant_join", f"{room_name}/{identity}")
    return _ok("participant_join", room=room_name, identity=identity,
               joined=True)


def participant_leave(room: str, identity: str) -> dict[str, Any]:
    room_name = _name(room, "room")
    identity = _name(identity, "identity")
    state = _load()
    r = _room(state, room_name)
    if identity not in r["participants"]:
        return _ok("participant_leave", room=room_name, identity=identity,
                   left=False, note="not joined")
    del r["participants"][identity]
    for track_id, subs in list(r["subscriptions"].items()):
        r["subscriptions"][track_id] = [x for x in subs if x != identity]
    _save(state)
    _audit("participant_leave", f"{room_name}/{identity}")
    return _ok("participant_leave", room=room_name, identity=identity,
               left=True)


def participant_list(room: str) -> dict[str, Any]:
    room_name = _name(room, "room")
    r = _room(_load(), room_name)
    rows = []
    for identity, p in sorted(r["participants"].items()):
        rows.append({
            "identity": identity,
            "joined_at": p["joined_at"],
            "can_publish": p["can_publish"],
            "can_subscribe": p["can_subscribe"],
        })
    return _ok("participant_list", room=room_name, participants=rows,
               count=len(rows))


# ---------------------------------------------------------------------------
# Tracks + subscriptions + fan-out
# ---------------------------------------------------------------------------
def track_publish(room: str, identity: str, kind: str = "video",
                  source: str = "camera", codec: str = "vp8",
                  layers: str = "q,h,m,f") -> dict[str, Any]:
    room_name = _name(room, "room")
    identity = _name(identity, "identity")
    kind = _safe_text(kind, 32).lower()
    source = _safe_text(source, 32).lower()
    codec = _safe_text(codec, 32).lower()
    layers = _safe_text(layers, 32).lower()
    if kind not in ("audio", "video", "data", "screen"):
        raise ValueError("kind must be audio|video|data|screen")
    chosen = [x.strip() for x in layers.split(",") if x.strip()]
    if not chosen or any(x not in _LAYERS for x in chosen):
        raise ValueError("layers must be a subset of q,h,m,f")
    state = _load()
    r = _room(state, room_name)
    p = r["participants"].get(identity)
    if not p or not p["can_publish"]:
        raise ValueError("participant missing or publish not granted")
    track_id = hashlib.sha256(
        f"{room_name}|{identity}|{kind}|{source}|{_now()}".encode("utf-8")
    ).hexdigest()[:20]
    r["tracks"][track_id] = {
        "id": track_id, "owner": identity, "kind": kind, "source": source,
        "codec": codec, "layers": sorted(chosen, key=lambda x: _LAYERS[x]),
        "muted": False, "published_at": _now(),
    }
    r["subscriptions"][track_id] = []
    _save(state)
    _audit("track_publish", f"{room_name}/{track_id}")
    return _ok("track_publish", room=room_name, track_id=track_id,
               kind=kind, layers=r["tracks"][track_id]["layers"])


def track_unpublish(room: str, track_id: str) -> dict[str, Any]:
    room_name = _name(room, "room")
    track_id = _name(track_id, "track_id")
    state = _load()
    r = _room(state, room_name)
    if track_id not in r["tracks"]:
        return _ok("track_unpublish", room=room_name, track_id=track_id,
                   unpublished=False, note="not found")
    del r["tracks"][track_id]
    r["subscriptions"].pop(track_id, None)
    _save(state)
    _audit("track_unpublish", f"{room_name}/{track_id}")
    return _ok("track_unpublish", room=room_name, track_id=track_id,
               unpublished=True)


def track_list(room: str) -> dict[str, Any]:
    room_name = _name(room, "room")
    r = _room(_load(), room_name)
    rows = []
    for tid, t in sorted(r["tracks"].items()):
        rows.append({
            "id": tid, "owner": t["owner"], "kind": t["kind"],
            "source": t["source"], "codec": t["codec"],
            "layers": t["layers"], "muted": t["muted"],
            "subscribers": r["subscriptions"].get(tid, []),
        })
    return _ok("track_list", room=room_name, tracks=rows, count=len(rows))


def track_mute(room: str, track_id: str, muted: bool = True) -> dict[str, Any]:
    room_name = _name(room, "room")
    track_id = _name(track_id, "track_id")
    state = _load()
    r = _room(state, room_name)
    t = r["tracks"].get(track_id)
    if not t:
        return _err("track_mute", "track not found")
    t["muted"] = bool(muted)
    _save(state)
    _audit("track_mute", f"{room_name}/{track_id}={bool(muted)}")
    return _ok("track_mute", room=room_name, track_id=track_id,
               muted=bool(muted))


def subscribe(room: str, identity: str, track_id: str) -> dict[str, Any]:
    room_name = _name(room, "room")
    identity = _name(identity, "identity")
    track_id = _name(track_id, "track_id")
    state = _load()
    r = _room(state, room_name)
    p = r["participants"].get(identity)
    if not p or not p["can_subscribe"]:
        raise ValueError("participant missing or subscribe not granted")
    if track_id not in r["tracks"]:
        raise ValueError("track not found")
    subs = r["subscriptions"].setdefault(track_id, [])
    if identity in subs:
        return _ok("subscribe", room=room_name, identity=identity,
                   track_id=track_id, subscribed=False, note="already subscribed")
    subs.append(identity)
    _save(state)
    _audit("subscribe", f"{room_name}/{identity}<-{track_id}")
    return _ok("subscribe", room=room_name, identity=identity,
               track_id=track_id, subscribed=True)


def unsubscribe(room: str, identity: str, track_id: str) -> dict[str, Any]:
    room_name = _name(room, "room")
    identity = _name(identity, "identity")
    track_id = _name(track_id, "track_id")
    state = _load()
    r = _room(state, room_name)
    subs = r["subscriptions"].get(track_id, [])
    if identity not in subs:
        return _ok("unsubscribe", room=room_name, identity=identity,
                   track_id=track_id, unsubscribed=False, note="not subscribed")
    r["subscriptions"][track_id] = [x for x in subs if x != identity]
    _save(state)
    _audit("unsubscribe", f"{room_name}/{identity}-x->{track_id}")
    return _ok("unsubscribe", room=room_name, identity=identity,
               track_id=track_id, unsubscribed=True)


def fanout(room: str, track_id: str, bandwidth_kbps: int = 1200) -> dict[str, Any]:
    """Plan an SFU fan-out without touching media or the network."""
    room_name = _name(room, "room")
    track_id = _name(track_id, "track_id")
    bandwidth = int(bandwidth_kbps)
    if not (50 <= bandwidth <= 100000):
        raise ValueError("bandwidth_kbps must be 50-100000")
    r = _room(_load(), room_name)
    track = r["tracks"].get(track_id)
    if not track:
        return _err("fanout", "track not found")
    affordable = [x for x in track["layers"] if _LAYERS[x] <= bandwidth]
    layer = max(affordable, key=lambda x: _LAYERS[x]) if affordable else None
    targets = []
    for identity in r["subscriptions"].get(track_id, []):
        targets.append({
            "identity": identity,
            "layer": layer,
            "kbps": _LAYERS[layer] if layer else 0,
        })
    return _ok("fanout", room=room_name, track_id=track_id,
               bandwidth_kbps=bandwidth, layer=layer, targets=targets,
               target_count=len(targets))


# ---------------------------------------------------------------------------
# Access tokens (stdlib HS256 JWT, secret never persisted or logged)
# ---------------------------------------------------------------------------
def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64decode(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + pad)


def _json_b64(obj: dict[str, Any]) -> str:
    return _b64(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def _secret(explicit: str | None = None) -> str:
    value = explicit or os.environ.get("OKTIMAS_LIVEKIT_TOKEN_SECRET", "")
    if not value or len(value) < 16:
        raise ValueError("set OKTIMAS_LIVEKIT_TOKEN_SECRET (>=16 chars) "
                         "or pass secret at call time")
    return value


def token_create(identity: str, room: str = "", ttl: int = 3600,
                 can_publish: bool = True, can_subscribe: bool = True,
                 secret: str | None = None) -> dict[str, Any]:
    identity = _name(identity, "identity")
    room = _name(room, "room") if room else ""
    ttl = int(ttl)
    if not (30 <= ttl <= 86400):
        raise ValueError("ttl must be 30-86400 seconds")
    key = _secret(secret)
    now = int(_now())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "iss": "oktimas-livekit-infra",
        "sub": identity,
        "iat": now,
        "nbf": now,
        "exp": now + ttl,
        "room": room,
        "grants": {"canPublish": bool(can_publish),
                   "canSubscribe": bool(can_subscribe)},
    }
    signing_input = _json_b64(header) + "." + _json_b64(payload)
    sig = _b64(hmac.new(key.encode("utf-8"), signing_input.encode("ascii"),
                        hashlib.sha256).digest())
    _audit("token_create", f"{identity}/{room or '*'}")
    return _ok("token_create", token=signing_input + "." + sig,
               identity=identity, room=room, ttl=ttl)


def token_verify(token: str, secret: str | None = None) -> dict[str, Any]:
    token = _safe_text(token, 8192)
    key = _secret(secret)
    parts = token.split(".")
    if len(parts) != 3:
        return _err("token_verify", "malformed token")
    try:
        header = json.loads(_b64decode(parts[0]))
    except Exception:
        return _err("token_verify", "bad header")
    if header.get("alg") != "HS256" or header.get("typ") != "JWT":
        return _err("token_verify", "unsupported alg (alg=none rejected)")
    signing_input = parts[0] + "." + parts[1]
    expect = _b64(hmac.new(key.encode("utf-8"), signing_input.encode("ascii"),
                           hashlib.sha256).digest())
    if not hmac.compare_digest(expect, parts[2]):
        return _err("token_verify", "signature mismatch")
    try:
        payload = json.loads(_b64decode(parts[1]))
    except Exception:
        return _err("token_verify", "bad payload")
    now = int(_now())
    if payload.get("iss") != "oktimas-livekit-infra":
        return _err("token_verify", "bad issuer")
    if int(payload.get("nbf", 0)) > now:
        return _err("token_verify", "not yet valid")
    if int(payload.get("exp", 0)) <= now:
        return _err("token_verify", "expired")
    return _ok("token_verify", identity=payload.get("sub"),
               room=payload.get("room", ""), grants=payload.get("grants", {}))


# ---------------------------------------------------------------------------
# Audit / stats / clean
# ---------------------------------------------------------------------------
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
    rooms = state["rooms"]
    participants = sum(len(r["participants"]) for r in rooms.values())
    tracks = sum(len(r["tracks"]) for r in rooms.values())
    subs = sum(sum(len(v) for v in r["subscriptions"].values())
               for r in rooms.values())
    return _ok("stats", version=_VERSION, upstream=_UPSTREAM,
               license=_LICENSE, rooms=len(rooms),
               participants=participants, tracks=tracks,
               subscriptions=subs, state_file=_STATE)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    state = _fresh()
    _save(state)
    _audit("clean", "state reset")
    return _ok("clean", cleaned=True)


# ---------------------------------------------------------------------------
# Dispatcher + command handler
# ---------------------------------------------------------------------------
def tool_livekit_infra(op: str = "check", name: str = "", identity: str = "",
                       room: str = "", track_id: str = "", kind: str = "video",
                       source: str = "camera", codec: str = "vp8",
                       layers: str = "q,h,m,f", metadata: str = "",
                       attributes: str = "", can_publish: bool = True,
                       can_subscribe: bool = True, max_participants: int = 10,
                       empty_timeout: int = 300, muted: bool = True,
                       bandwidth_kbps: int = 1200, ttl: int = 3600,
                       token: str = "", secret: str | None = None,
                       confirm: str = "", limit: int = 20) -> dict[str, Any]:
    """LiveKit Infra dispatcher — never raises, always returns a dict."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM,
                       license=_LICENSE, layers=_LAYERS,
                       features=["rooms", "participants", "tracks",
                                 "fanout", "tokens", "audit"])
        if op == "room_create":
            return room_create(name or room, max_participants, empty_timeout)
        if op == "room_list":
            return room_list()
        if op == "room_show":
            return room_show(name or room)
        if op == "room_delete":
            return room_delete(name or room, confirm)
        if op == "participant_join":
            return participant_join(room or name, identity, metadata,
                                    attributes, can_publish, can_subscribe)
        if op == "participant_leave":
            return participant_leave(room or name, identity)
        if op == "participant_list":
            return participant_list(room or name)
        if op == "track_publish":
            return track_publish(room or name, identity, kind, source,
                                 codec, layers)
        if op == "track_unpublish":
            return track_unpublish(room or name, track_id)
        if op == "track_list":
            return track_list(room or name)
        if op == "track_mute":
            return track_mute(room or name, track_id, muted)
        if op == "subscribe":
            return subscribe(room or name, identity, track_id)
        if op == "unsubscribe":
            return unsubscribe(room or name, identity, track_id)
        if op == "fanout":
            return fanout(room or name, track_id, bandwidth_kbps)
        if op == "token_create":
            return token_create(identity, room or name, ttl, can_publish,
                                can_subscribe, secret)
        if op == "token_verify":
            return token_verify(token, secret)
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_livekit_infra_command(text: str, user_input: str = "") -> str:
    """master_brain route: `livekit_infra <op> [key=value ...]`."""
    try:
        parts = str(text or "").split()
        op = parts[1] if len(parts) > 1 else "check"
        kv: dict[str, str] = {}
        for item in parts[2:]:
            if "=" in item:
                k, v = item.split("=", 1)
                kv[k.strip().lower()] = v.strip()
        kwargs: dict[str, Any] = {}
        for key, value in kv.items():
            if key in ("can_publish", "can_subscribe", "muted"):
                kwargs[key] = value.lower() in ("1", "true", "yes", "on")
            elif key in ("max_participants", "empty_timeout", "bandwidth_kbps",
                         "ttl", "limit"):
                try:
                    kwargs[key] = int(value)
                except ValueError:
                    return _redact(f"invalid integer for {key}")
            else:
                kwargs[key] = value
        result = tool_livekit_infra(op=op, **kwargs)
        return json.dumps(result, ensure_ascii=False)
    except Exception as exc:
        return json.dumps(_err("command", f"{type(exc).__name__}: {exc}"))


__all__ = [
    "tool_livekit_infra", "handle_livekit_infra_command", "room_create",
    "room_list", "room_show", "room_delete", "participant_join",
    "participant_leave", "participant_list", "track_publish",
    "track_unpublish", "track_list", "track_mute", "subscribe",
    "unsubscribe", "fanout", "token_create", "token_verify", "events",
    "stats", "clean", "VERSION",
]

VERSION = _VERSION
