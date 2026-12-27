"""User-triggered actions and event-driven listeners.

Ported from the email-agent demo's action/listener creator skills, but with a
declarative, whitelisted step model instead of generated code.
"""
import json
import os
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_STORE_PATH = _PROJECT_ROOT / "brain" / "pca" / "automation.json"
_LOCK = threading.Lock()


def _store_path():
    override = os.environ.get("OKTIMAS_AUTOMATION_STORE", "").strip()
    return Path(override) if override else _STORE_PATH

EVENT_TYPES = {
    "email_received", "email_sent", "email_starred", "email_archived",
    "email_labeled", "scheduled_time", "file_created", "webhook",
}
ALLOWED_OPS = {
    "notify", "email_search", "email_send", "email_archive", "email_label",
    "email_star", "run_tool", "write_file", "webhook",
}
MAX_ITEMS = 200
MAX_STEPS = 12


def _empty():
    return {"actions": [], "listeners": [], "log": []}


def _load():
    path = _store_path()
    if not path.is_file():
        return _empty()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return _empty()
    if not isinstance(data, dict):
        return _empty()
    for key in ("actions", "listeners", "log"):
        if not isinstance(data.get(key), list):
            data[key] = []
    return data


def _save(data):
    path = _store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def _validate_steps(steps):
    if not isinstance(steps, list) or not steps or len(steps) > MAX_STEPS:
        raise ValueError(f"steps must be a list of 1-{MAX_STEPS} objects")
    clean = []
    for step in steps:
        if not isinstance(step, dict):
            raise ValueError("each step must be an object")
        op = str(step.get("op", "")).strip()
        if op not in ALLOWED_OPS:
            raise ValueError(f"op '{op}' is not allowed")
        clean.append({key: value for key, value in step.items() if key != "op"} | {"op": op})
    return clean


def create_action(name="", description="", params=None, steps=None):
    name = str(name or "").strip()
    if not name or len(name) > 120:
        raise ValueError("action name must be 1-120 characters")
    clean_steps = _validate_steps(steps)
    params = params or []
    if not isinstance(params, list) or len(params) > 20:
        raise ValueError("params must be a list of at most 20 items")
    with _LOCK:
        data = _load()
        if any(item["name"].casefold() == name.casefold() for item in data["actions"]):
            raise ValueError(f"action '{name}' already exists")
        action = {
            "id": uuid.uuid4().hex[:12],
            "name": name,
            "description": str(description or "")[:500],
            "params": params,
            "steps": clean_steps,
            "created": datetime.now().isoformat(timespec="seconds"),
            "runs": 0,
        }
        data["actions"].append(action)
        if len(data["actions"]) > MAX_ITEMS:
            data["actions"] = data["actions"][-MAX_ITEMS:]
        _save(data)
    return action


def list_actions():
    return _load()["actions"]


def delete_action(action_id):
    with _LOCK:
        data = _load()
        before = len(data["actions"])
        data["actions"] = [item for item in data["actions"] if item["id"] != action_id]
        _save(data)
        return len(data["actions"]) != before


def _render(template, context):
    text = str(template or "")
    for key, value in (context or {}).items():
        text = text.replace("{" + str(key) + "}", str(value))
    return text


def _default_handlers():
    def notify(message, **_kwargs):
        from brain.pc_auto_core import notify as pc_notify
        pc_notify("OKTIMAS Automation", str(message)[:300])
        return "notified"

    def write_file(path, content="", **_kwargs):
        from pathlib import Path as _Path
        target = _Path(str(path)).expanduser()
        if not target.is_absolute():
            target = _PROJECT_ROOT / target
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(str(content), encoding="utf-8")
        return str(target)

    def run_tool(tool="", args=None, **_kwargs):
        from brain.tool_registry import run_tool as registry_run
        return str(registry_run(str(tool), **(args or {})))[:2000]

    def email_send(to="", subject="", body="", **_kwargs):
        from tools.email_engine import send
        return str(send(to=to, subject=subject, body=body))

    def email_search(query="", limit=5, **_kwargs):
        from tools.imap_inbox import inbox
        try:
            limit = int(limit)
        except (TypeError, ValueError):
            limit = 5
        limit = max(1, min(10, limit))
        return str(inbox(limit=limit, query=str(query or "")))[:2000]

    def _readonly(label):
        def blocked(**_kwargs):
            return (f"⛔ {label} blocked — OKTIMAS IMAP read-only hai; "
                    "mailbox change ke liye user ki explicit approval chahiye")
        return blocked

    return {
        "notify": notify,
        "write_file": write_file,
        "run_tool": run_tool,
        "email_send": email_send,
        "email_search": email_search,
        "email_archive": _readonly("Email archive"),
        "email_label": _readonly("Email label"),
        "email_star": _readonly("Email star"),
    }


def run_action(action_id, params=None, handlers=None, dry_run=False):
    action = next(
        (item for item in _load()["actions"] if item["id"] == action_id), None
    )
    if action is None:
        raise ValueError("action not found")
    context = dict(params or {})
    available = _default_handlers()
    available.update(handlers or {})
    results = []
    for step in action["steps"]:
        op = step["op"]
        payload = {key: _render(value, context) if isinstance(value, str) else value
                   for key, value in step.items() if key != "op"}
        if dry_run:
            results.append({"op": op, "payload": payload, "executed": False})
            continue
        handler = available.get(op)
        if handler is None:
            results.append({"op": op, "status": "skipped (no handler)"})
            continue
        try:
            results.append({"op": op, "status": "ok", "result": handler(**payload)})
        except Exception as exc:
            results.append({"op": op, "status": "error", "error": str(exc)[:300]})
    if not dry_run:
        with _LOCK:
            data = _load()
            for item in data["actions"]:
                if item["id"] == action_id:
                    item["runs"] = int(item.get("runs", 0)) + 1
            data["log"].append({
                "ts": datetime.now().isoformat(timespec="seconds"),
                "kind": "action",
                "name": action["name"],
                "results": len(results),
            })
            data["log"] = data["log"][-200:]
            _save(data)
    return {"action": action["name"], "results": results}


def create_listener(name="", event="", filters=None, steps=None,
                    cooldown_seconds=900):
    name = str(name or "").strip()
    if not name or len(name) > 120:
        raise ValueError("listener name must be 1-120 characters")
    event = str(event or "").strip()
    if event not in EVENT_TYPES:
        raise ValueError(f"event must be one of: {', '.join(sorted(EVENT_TYPES))}")
    if not isinstance(filters, dict) or not filters:
        raise ValueError("filters must be a non-empty object")
    clean_steps = _validate_steps(steps)
    cooldown = max(0, int(cooldown_seconds))
    with _LOCK:
        data = _load()
        if any(item["name"].casefold() == name.casefold() for item in data["listeners"]):
            raise ValueError(f"listener '{name}' already exists")
        listener = {
            "id": uuid.uuid4().hex[:12],
            "name": name,
            "event": event,
            "filters": filters,
            "steps": clean_steps,
            "cooldown_seconds": cooldown,
            "enabled": True,
            "last_fired": 0.0,
            "created": datetime.now().isoformat(timespec="seconds"),
        }
        data["listeners"].append(listener)
        if len(data["listeners"]) > MAX_ITEMS:
            data["listeners"] = data["listeners"][-MAX_ITEMS:]
        _save(data)
    return listener


def list_listeners():
    return _load()["listeners"]


def set_listener_enabled(listener_id, enabled):
    with _LOCK:
        data = _load()
        for item in data["listeners"]:
            if item["id"] == listener_id:
                item["enabled"] = bool(enabled)
                _save(data)
                return True
    return False


def delete_listener(listener_id):
    with _LOCK:
        data = _load()
        before = len(data["listeners"])
        data["listeners"] = [item for item in data["listeners"]
                             if item["id"] != listener_id]
        _save(data)
        return len(data["listeners"]) != before


def _matches(filters, payload):
    for key, expected in filters.items():
        if key.endswith("_contains"):
            field = key[:-9]
            if str(expected).casefold() not in str(payload.get(field, "")).casefold():
                return False
        elif key.endswith("_any"):
            field = key[:-4]
            haystack = str(payload.get(field, "")).casefold()
            if not any(str(item).casefold() in haystack for item in expected):
                return False
        elif payload.get(key) != expected:
            return False
    return True


def dispatch(event, payload=None, handlers=None, dry_run=False):
    payload = payload or {}
    fired = []
    now = time.time()
    with _LOCK:
        data = _load()
        matches = []
        for listener in data["listeners"]:
            if not listener.get("enabled"):
                continue
            if listener["event"] != event:
                continue
            if now - float(listener.get("last_fired", 0)) < listener["cooldown_seconds"]:
                continue
            if _matches(listener["filters"], payload):
                matches.append(listener)

    available = _default_handlers()
    available.update(handlers or {})
    for listener in matches:
        results = []
        for step in listener["steps"]:
            op = step["op"]
            args = {key: _render(value, payload) if isinstance(value, str) else value
                    for key, value in step.items() if key != "op"}
            if dry_run:
                results.append({"op": op, "payload": args, "executed": False})
                continue
            handler = available.get(op)
            if handler is None:
                results.append({"op": op, "status": "skipped (no handler)"})
                continue
            try:
                results.append({"op": op, "status": "ok", "result": handler(**args)})
            except Exception as exc:
                results.append({"op": op, "status": "error", "error": str(exc)[:300]})
        fired.append({"listener": listener["name"], "results": results})
        if not dry_run:
            with _LOCK:
                fresh = _load()
                for item in fresh["listeners"]:
                    if item["id"] == listener["id"]:
                        item["last_fired"] = now
                fresh["log"].append({
                    "ts": datetime.now().isoformat(timespec="seconds"),
                    "kind": "listener",
                    "name": listener["name"],
                    "event": event,
                })
                fresh["log"] = fresh["log"][-200:]
                _save(fresh)
    return {"event": event, "fired": fired, "count": len(fired)}


def recent_log(limit=50):
    return _load()["log"][-max(1, int(limit)):]
