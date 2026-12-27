"""Persistent, bounded quick actions for the local Oktimas dashboard."""
import json
import os
import threading
import uuid


_ACTIONS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "brain", "pca", "dashboard_quick_actions.json",
)
_LOCK = threading.RLock()
_MAX_ACTIONS = 12
_MAX_LABEL_LENGTH = 40
_MAX_COMMAND_LENGTH = 300


def _load():
    try:
        with open(_ACTIONS_FILE, "r", encoding="utf-8") as file:
            actions = json.load(file)
    except FileNotFoundError:
        return []
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Quick actions load failed: {exc}") from exc
    if not isinstance(actions, list):
        raise RuntimeError("Quick actions data is invalid; expected a list.")
    if len(actions) > _MAX_ACTIONS or any(
        not isinstance(action, dict)
        or not isinstance(action.get("id"), str)
        or not isinstance(action.get("label"), str)
        or not isinstance(action.get("command"), str)
        for action in actions
    ):
        raise RuntimeError("Quick actions data contains invalid entries.")
    return actions


def _save(actions):
    directory = os.path.dirname(_ACTIONS_FILE)
    os.makedirs(directory, exist_ok=True)
    temp_path = _ACTIONS_FILE + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(actions, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_path, _ACTIONS_FILE)
    except OSError:
        try:
            os.remove(temp_path)
        except FileNotFoundError:
            pass
        raise


def list_actions():
    try:
        with _LOCK:
            return {"ok": True, "actions": _load()}
    except (OSError, RuntimeError) as exc:
        return {"ok": False, "error": str(exc)}


def add_action(label, command):
    if not isinstance(label, str) or not isinstance(command, str):
        return {"ok": False, "error": "label and command must be text"}
    label, command = label.strip(), command.strip()
    if not label or len(label) > _MAX_LABEL_LENGTH:
        return {"ok": False, "error": "label is required and limited to 40 characters"}
    if not command or len(command) > _MAX_COMMAND_LENGTH:
        return {"ok": False, "error": "command is required and limited to 300 characters"}
    action = {"id": uuid.uuid4().hex, "label": label, "command": command}
    try:
        with _LOCK:
            actions = _load()
            if len(actions) >= _MAX_ACTIONS:
                return {"ok": False, "error": "Maximum 12 quick actions allowed"}
            actions.append(action)
            _save(actions)
        return {"ok": True, "action": action}
    except (OSError, RuntimeError) as exc:
        return {"ok": False, "error": str(exc)}


def import_legacy_actions(legacy_actions):
    if not isinstance(legacy_actions, list) or len(legacy_actions) > _MAX_ACTIONS:
        return {"ok": False, "error": "legacy actions must be a list of at most 12 items"}
    normalized = []
    for legacy in legacy_actions:
        if not isinstance(legacy, dict):
            return {"ok": False, "error": "legacy action entry must be an object"}
        label = legacy.get("label")
        command = legacy.get("command")
        if not isinstance(label, str) or not isinstance(command, str):
            return {"ok": False, "error": "legacy action label and command must be text"}
        label, command = label.strip(), command.strip()
        if (not label or len(label) > _MAX_LABEL_LENGTH
                or not command or len(command) > _MAX_COMMAND_LENGTH):
            return {"ok": False, "error": "legacy action contains invalid field lengths"}
        normalized.append({
            "id": uuid.uuid4().hex,
            "label": label,
            "command": command,
        })
    try:
        with _LOCK:
            actions = _load()
            existing = {
                (action["label"].casefold(), action["command"].casefold())
                for action in actions
            }
            additions = [
                action for action in normalized
                if (action["label"].casefold(), action["command"].casefold())
                not in existing
            ]
            if len(actions) + len(additions) > _MAX_ACTIONS:
                return {
                    "ok": False,
                    "error": "Legacy actions exceed remaining capacity; remove actions before migration",
                }
            if additions:
                actions.extend(additions)
                _save(actions)
            return {"ok": True, "actions": actions, "imported": bool(additions)}
    except (OSError, RuntimeError) as exc:
        return {"ok": False, "error": str(exc)}


def remove_action(action_id):
    if not isinstance(action_id, str) or len(action_id) != 32:
        return {"ok": False, "error": "valid action ID required"}
    try:
        int(action_id, 16)
    except ValueError:
        return {"ok": False, "error": "valid action ID required"}
    try:
        with _LOCK:
            actions = _load()
            remaining = [action for action in actions if action["id"] != action_id]
            if len(remaining) == len(actions):
                return {"ok": False, "error": "quick action not found"}
            _save(remaining)
        return {"ok": True}
    except (OSError, RuntimeError) as exc:
        return {"ok": False, "error": str(exc)}
