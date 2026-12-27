"""OPA-style policy engine for OKTIMAS (offline, deterministic).

Open Policy Agent's model is copied at the *interface* level: policies are data,
evaluation returns allow/deny plus the rule that matched, and the default is
deny. Policies are plain JSON so they can be reviewed and versioned like code.

License note: interface-inspired by open-policy-agent/opa (Apache-2.0); this is
an independent implementation with no OPA binary or Go dependency.

Policy shape::

    {"name": "trust", "default": "deny", "rules": [
        {"id": "admin-ok", "effect": "allow",
         "when": [{"field": "role", "op": "eq", "value": "admin"}]},
        {"id": "no-delete", "effect": "deny",
         "when": [{"field": "action", "op": "contains", "value": "delete"}]}
    ]}

Ops: eq, ne, in, not_in, contains, startswith, endswith, gt, gte, lt, lte,
exists, regex.
"""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Dict, List, Optional

_STORE = os.environ.get(
    "OKTIMAS_OPA_STORE",
    os.path.join(os.path.dirname(__file__), "pca", "opa_policies.json"),
)

_OPS = {"eq", "ne", "in", "not_in", "contains", "startswith", "endswith",
        "gt", "gte", "lt", "lte", "exists", "regex"}


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _load() -> Dict[str, dict]:
    try:
        with open(_STORE, encoding="utf-8") as f:
            raw = json.load(f)
        return raw if isinstance(raw, dict) else {}
    except Exception:
        return {}


def _save(store: Dict[str, dict]) -> None:
    os.makedirs(os.path.dirname(_STORE), exist_ok=True)
    tmp = _STORE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=2)
    os.replace(tmp, _STORE)


def _get(data: Dict[str, Any], path: str) -> Any:
    cur: Any = data
    for part in str(path or "").split("."):
        if not part:
            continue
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def _match(actual: Any, op: str, expected: Any) -> bool:
    try:
        if op == "exists":
            return actual is not None
        if actual is None:
            return op == "ne"
        if op == "eq":
            return actual == expected
        if op == "ne":
            return actual != expected
        if op == "in":
            return actual in expected
        if op == "not_in":
            return actual not in expected
        if op == "contains":
            return str(expected) in str(actual)
        if op == "startswith":
            return str(actual).startswith(str(expected))
        if op == "endswith":
            return str(actual).endswith(str(expected))
        if op == "gt":
            return float(actual) > float(expected)
        if op == "gte":
            return float(actual) >= float(expected)
        if op == "lt":
            return float(actual) < float(expected)
        if op == "lte":
            return float(actual) <= float(expected)
        if op == "regex":
            return re.search(str(expected), str(actual)) is not None
    except (TypeError, ValueError):
        return False
    return False


def validate_policy(policy: dict) -> List[str]:
    """Return a list of structural problems (empty list == valid)."""
    problems: List[str] = []
    if not isinstance(policy, dict):
        return ["policy must be an object"]
    if policy.get("default", "deny") not in ("allow", "deny"):
        problems.append("default must be 'allow' or 'deny'")
    rules = policy.get("rules", [])
    if not isinstance(rules, list):
        return problems + ["rules must be a list"]
    for i, rule in enumerate(rules):
        if not isinstance(rule, dict):
            problems.append(f"rules[{i}] must be an object")
            continue
        if not rule.get("id"):
            problems.append(f"rules[{i}].id missing")
        if rule.get("effect") not in ("allow", "deny"):
            problems.append(f"rules[{i}].effect must be allow|deny")
        when = rule.get("when", [])
        if not isinstance(when, list):
            problems.append(f"rules[{i}].when must be a list")
            continue
        for j, cond in enumerate(when):
            if not isinstance(cond, dict) or "field" not in cond:
                problems.append(f"rules[{i}].when[{j}] needs field")
            elif cond.get("op", "eq") not in _OPS:
                problems.append(f"rules[{i}].when[{j}].op unsupported")
    return problems


def evaluate(policy: dict, data: Dict[str, Any], want: str = "") -> dict:
    """Evaluate `data` against `policy`.

    First matching rule wins. With want="allow" the result reports whether the
    allow decision was reached; with want="deny" it reports whether a deny rule
    matched. Default effect is used when no rule matches.
    """
    problems = validate_policy(policy)
    if problems:
        return {"allowed": False, "decision": "deny", "reason": "invalid policy",
                "problems": problems, "matched": None}

    want = str(want or "").lower()
    rules = policy.get("rules", [])
    for rule in rules:
        if all(_match(_get(data, c.get("field", "")), c.get("op", "eq"), c.get("value"))
               for c in rule.get("when", [])):
            effect = rule.get("effect", "deny")
            if want == "deny":
                if effect == "deny":
                    return {"allowed": False, "decision": "deny", "reason": "deny rule matched",
                            "matched": rule.get("id")}
                continue
            return {"allowed": effect == "allow", "decision": effect,
                    "reason": f"rule {rule.get('id')} matched",
                    "matched": rule.get("id")}

    default = policy.get("default", "deny")
    return {"allowed": default == "allow", "decision": default,
            "reason": "default", "matched": None}


def check(policy_name: str, data: Optional[Dict[str, Any]] = None,
          action: str = "", want: str = "") -> dict:
    """Evaluate a stored policy, appending the decision to an audit trail."""
    store = _load()
    policy = store.get(policy_name)
    if not isinstance(policy, dict):
        return {"allowed": False, "decision": "deny", "reason": f"policy not found: {policy_name}"}
    payload = dict(data or {})
    if action:
        payload.setdefault("action", action)
    result = evaluate(policy, payload, want=want)
    result.update({"policy": policy_name, "input": payload, "at": _now()})
    trail = store.setdefault("_audit", [])
    trail.append({"at": result["at"], "policy": policy_name, "action": payload.get("action", ""),
                  "decision": result["decision"], "matched": result.get("matched")})
    del trail[:-500]
    _save(store)
    return result


def put_policy(name: str, policy: dict) -> dict:
    """Validate and persist a policy under `name`."""
    problems = validate_policy(policy)
    if problems:
        return {"ok": False, "problems": problems}
    store = _load()
    store[str(name)] = policy
    _save(store)
    return {"ok": True, "name": str(name), "rules": len(policy.get("rules", []))}


def list_policies() -> list:
    return sorted(k for k in _load() if not k.startswith("_"))


def get_policy(name: str) -> dict:
    """Return a stored policy, or {} when absent."""
    policy = _load().get(str(name or ""))
    return policy if isinstance(policy, dict) else {}


def audit_trail(limit: int = 20) -> list:
    try:
        limit = max(1, min(200, int(limit)))
    except (TypeError, ValueError):
        limit = 20
    return list(_load().get("_audit", []))[-limit:]


def handle_opa_command(text: str, raw: str = "") -> str:
    """Tiny CLI: `opa list | opa show <name> | opa check <name> '<json>' | opa audit`."""
    parts = (text or "").split()
    if not parts or parts[0] in ("help", ""):
        return "opa list | opa show <name> | opa check <name> <json> | opa audit"
    cmd = parts[0].lower()
    if cmd == "list":
        return "\n".join(list_policies()) or "(no policies)"
    if cmd == "show" and len(parts) > 1:
        return json.dumps(_load().get(parts[1], {}), ensure_ascii=False, indent=2)
    if cmd == "check" and len(parts) > 1:
        payload = json.loads(raw.split(" ", 2)[2]) if raw and raw.count(" ") >= 2 else {}
        return json.dumps(check(parts[1], payload), ensure_ascii=False, indent=2)
    if cmd == "audit":
        return json.dumps(audit_trail(), ensure_ascii=False, indent=2)
    return "unknown command; try: opa help"


__all__ = ["evaluate", "check", "put_policy", "get_policy", "list_policies",
           "audit_trail", "validate_policy", "handle_opa_command"]
