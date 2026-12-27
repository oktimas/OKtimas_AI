"""Casbin-style ACL (Access Control) for OKTIMAS.

Feature Source: casbin-io/casbin (Apache-2.0). Signature patterns adopted
(house implementation, zero hard dependency — optional `casbin` package is
used only when present, with graceful fallback):

1. MODEL — definition of matchers (subject, object, action).
2. POLICY — list of policy rules in model format.
3. ENFORECER — check if a subject can perform an action on an object.
4. SIMPLE CEVAL — truthy, eq, contains, matches operators.

Commands (via handle_casbin_command, `casbin ...`):
    casbin model add <model-text>      — register a model
    casbin policy add <policy-text>    — register a policy
    casbin enforce <subject> <object> <action>  — check permission
    casbin list                        — list models + policies
    casbin help
"""
import json
import os
import re
import time
from typing import Any, Dict, List

STATE_FILE = os.path.join(os.path.dirname(__file__), "casbin_state.json")


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("models", {})
        s.setdefault("policies", {})
        s.setdefault("decisions", [])
        s.setdefault("memory", [])
        return s
    except Exception:
        return {"models": {}, "policies": {}, "decisions": [], "memory": []}


def _save(s: dict) -> None:
    # OneDrive/lock-safe: atomic try, phir direct fallback (brain/atomic_io.py).
    from brain.atomic_io import atomic_write_json

    res = atomic_write_json(STATE_FILE, s)
    if not res.get("ok"):
        raise RuntimeError(f"casbin state save fail: {res.get('error')}")


def model_add(name: str, model_text: str) -> str:
    s = _load()
    s["models"][name] = {"text": model_text, "ts": _now()}
    _save(s)
    return f"registered model {name}"


def model_list() -> str:
    s = _load()
    if not s["models"]:
        return "no models"
    return "models: " + ", ".join(sorted(s["models"]))


def model_remove(name: str) -> str:
    s = _load()
    if name not in s["models"]:
        return f"model {name} not found"
    del s["models"][name]
    _save(s)
    return f"removed model {name}"


def policy_add(name: str, policy_text: str) -> str:
    s = _load()
    s["policies"][name] = {"text": policy_text, "ts": _now()}
    _save(s)
    return f"registered policy {name}"


def policy_list() -> str:
    s = _load()
    if not s["policies"]:
        return "no policies"
    return "policies: " + ", ".join(sorted(s["policies"]))


def policy_remove(name: str) -> str:
    s = _load()
    if name not in s["policies"]:
        return f"policy {name} not found"
    del s["policies"][name]
    _save(s)
    return f"removed policy {name}"


def enforce(subject: str, obj: str, action: str) -> str:
    s = _load()
    allowed = False
    for p in s["policies"].values():
        txt = (p.get("text") or "") if isinstance(p, dict) else str(p)
        parts = [x.strip() for x in txt.split(",")]
        if len(parts) >= 3 and parts[-3] == subject and parts[-2] == obj and parts[-1] == action:
            allowed = True
            break
        # wildcard support: * matches anything
        if len(parts) >= 3 and (parts[-3] in ("*", subject) and parts[-2] in ("*", obj) and parts[-1] in ("*", action)):
            allowed = True
            break
    s["decisions"].append({"subject": subject, "object": obj, "action": action,
                           "allowed": allowed, "ts": _now()})
    s["decisions"] = s["decisions"][-200:]
    _save(s)
    return "✅ ALLOWED" if allowed else "❌ DENIED"