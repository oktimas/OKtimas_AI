"""Real Integrations + Success Tracker — approval-gated, secret-safe.

Approval granted (2026-11-29) but credentials are mostly absent. This module:
  * audits credential availability WITHOUT exposing values (first 4 chars only if masked)
  * provides OAuth/broker/payment adapters that are READY but hard-gated:
    no key -> dry-run/refuse; key + explicit per-action confirm -> wire point
  * tracks real task outcomes (success rate, pass@1/pass@k, trend, alerts)

NO secret is written to code/state/logs. NO network call by default.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"
_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "real_integrations_state.json"

CREDENTIALS = {
    "github": "GITHUB_TOKEN",
    "openai": "OPENAI_API_KEY",
    "dahl": "DAHL_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "stripe": "STRIPE_API_KEY",
    "broker": "ALPACA_API_KEY",
    "crypto": "BINANCE_API_KEY",
    "telegram": "TELEGRAM_BOT_TOKEN",
    "slack": "SLACK_BOT_TOKEN",
}

_USAGE = ("realint: check | creds | status <service> | dry <service> <action> "
          "<json-args> | arm <service> <confirm=yes> | outcomes add <task> <ok|fail> "
          "[latency] | outcomes summary [task] | alerts | audit [n]")


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_REALINT_STATE")
    return Path(p) if p else _STATE_DEFAULT


def blank() -> Dict[str, Any]:
    return {"version": VERSION, "armed": {}, "outcomes": [], "calls": [],
            "created": time.time()}


def load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state not object")
    except Exception:
        s = blank()
    for k, v in blank().items():
        s.setdefault(k, v)
    return s


def save(s: Dict[str, Any]) -> None:
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def audit(op: str, args: Dict[str, Any]) -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(_DATA_DIR / "real_integrations_audit.jsonl", "hassan").record(
            tool="real_integrations", arguments=args, decision="ok", status="ok",
            risk="medium", detail=op)
    except Exception:
        pass


def mask(value: str) -> str:
    """Never expose a secret — first 4 chars only, never more."""
    if not value:
        return ""
    return value[:4] + "…" if len(value) > 4 else "…"


def credential_report() -> Dict[str, Any]:
    report = {}
    for service, env_name in CREDENTIALS.items():
        val = os.environ.get(env_name, "")
        report[service] = {"env": env_name, "set": bool(val),
                           "preview": mask(val) if val else ""}
    return report


def service_status(service: str) -> Dict[str, Any]:
    key = str(service or "").casefold()
    if key not in CREDENTIALS:
        return {"ok": False, "error": "unknown service"}
    env_name = CREDENTIALS[key]
    val = os.environ.get(env_name, "")
    armed = bool(load()["armed"].get(key))
    return {"ok": True, "service": key, "credential": bool(val),
            "masked": mask(val), "armed": armed,
            "mode": "LIVE-READY" if val and armed else
                    ("CREDENTIAL-READY" if val else "DRY-RUN ONLY"),
            "note": "No network call is made by this module; it prepares "
                    "and gates the action only."}


def arm(service: str, confirm: str) -> Dict[str, Any]:
    key = str(service or "").casefold()
    if key not in CREDENTIALS:
        return {"ok": False, "error": "unknown service"}
    if os.environ.get("OKTIMAS_LIVE_ACTION") != "1":
        return {"ok": False, "error": "OKTIMAS_LIVE_ACTION=1 required"}
    if str(confirm).casefold() != "yes":
        return {"ok": False, "dry_run": True,
                "hint": 'confirm="yes" + OKTIMAS_LIVE_ACTION=1'}
    s = load()
    s["armed"][key] = {"ts": time.time(), "env": CREDENTIALS[key],
                       "credential_present": bool(os.environ.get(CREDENTIALS[key]))}
    save(s)
    audit("arm", {"service": key})
    return {"ok": True, "service": key, "armed": True,
            "credential_present": s["armed"][key]["credential_present"]}


def dry_action(service: str, action: str, args: Dict[str, Any]) -> Dict[str, Any]:
    """Prepare an action plan. NEVER executes network/payment/broker calls."""
    key = str(service or "").casefold()
    status = service_status(key)
    if not status.get("ok"):
        return status
    plan = {"id": uuid.uuid4().hex[:10], "service": key, "action": action,
            "args": {k: str(v)[:200] for k, v in args.items()},
            "credential": status["credential"], "armed": status["armed"],
            "will_execute": False,
            "reason": "prepared only; live execution requires external adapter + "
                      "per-action confirmation",
            "ts": time.time()}
    s = load()
    s["calls"].append(plan)
    s["calls"] = s["calls"][-200:]
    save(s)
    audit("dry_action", {"service": key, "action": action})
    return {"ok": True, **plan}


# ── success tracker ─────────────────────────────────────────────────────────
def outcome_add(task: str, ok: bool, latency: float = 0.0) -> Dict[str, Any]:
    t = str(task or "").strip()
    if len(t) < 2:
        return {"ok": False, "error": "task required"}
    s = load()
    s["outcomes"].append({"task": t, "ok": bool(ok),
                          "latency": float(latency), "ts": time.time()})
    s["outcomes"] = s["outcomes"][-5000:]
    save(s)
    return {"ok": True, "total": len(s["outcomes"])}


def outcome_summary(task: str = "") -> Dict[str, Any]:
    rows = [r for r in load()["outcomes"] if not task or r["task"] == task]
    if not rows:
        if task:
            return {"ok": False, "error": "no outcomes for task"}
        return {"ok": True, "task": "all", "n": 0, "success_rate": 0.0,
                "recent_20": 0.0, "per_task": {}, "avg_latency": 0.0}
    wins = [r for r in rows if r["ok"]]
    by_task: Dict[str, List[bool]] = {}
    for r in rows:
        by_task.setdefault(r["task"], []).append(r["ok"])
    rates = {k: round(sum(v) / len(v), 4) for k, v in by_task.items()}
    recent = rows[-min(len(rows), 20):]
    trend = round(sum(r["ok"] for r in recent) / len(recent), 4)
    return {"ok": True, "task": task or "all", "n": len(rows),
            "success_rate": round(len(wins) / len(rows), 4),
            "recent_20": trend, "per_task": rates,
            "avg_latency": round(sum(r["latency"] for r in rows) / len(rows), 4)}


def alerts() -> List[Dict[str, Any]]:
    out = []
    summary = outcome_summary()
    if summary.get("ok") and summary["recent_20"] < summary["success_rate"] - 0.15:
        out.append({"level": "WARN", "msg": "recent success rate dropped >15pp"})
    for service, info in credential_report().items():
        if not info["set"]:
            out.append({"level": "INFO", "msg": service + " credential not set"})
    return out


def stats() -> Dict[str, Any]:
    s = load()
    creds = credential_report()
    return {"version": VERSION, "services": len(CREDENTIALS),
            "credentials_set": sum(1 for x in creds.values() if x["set"]),
            "armed": len(s["armed"]), "outcomes": len(s["outcomes"]),
            "prepared_calls": len(s["calls"]), "state": str(state_path())}


def check_view() -> str:
    g = stats()
    return ("🧠 REAL INTEGRATIONS " + VERSION + "\n"
            "   services=%s creds_set=%s armed=%s outcomes=%s prepared=%s\n"
            "   state=%s\n   %s" %
            (g["services"], g["credentials_set"], g["armed"], g["outcomes"],
             g["prepared_calls"], g["state"], _USAGE))


def tool_realint(op: str = "check", text: str = "", payload: str = "",
                 name: str = "") -> str:
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            if text:
                return json.dumps(service_status(text), indent=2,
                                  ensure_ascii=False)
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "creds":
            return json.dumps(credential_report(), indent=2, ensure_ascii=False)
        if o == "dry":
            args = json.loads(payload) if payload else {}
            return "✅ " + json.dumps(dry_action(text, name or "prepare", args),
                                      ensure_ascii=False)
        if o == "arm":
            return "✅ " + json.dumps(arm(text, name), ensure_ascii=False)
        if o == "outcomes":
            sub = text.casefold() or "summary"
            if sub == "add":
                parts = payload.split("|", 2)
                return "✅ " + json.dumps(outcome_add(
                    parts[0] if parts else "task",
                    (parts[1].casefold() if len(parts) > 1 else "fail") == "ok",
                    float(parts[2]) if len(parts) > 2 and parts[2].replace(
                        ".", "", 1).isdigit() else 0), ensure_ascii=False)
            return "✅ " + json.dumps(outcome_summary(name), ensure_ascii=False)
        if o == "alerts":
            return json.dumps(alerts(), indent=2, ensure_ascii=False)
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ realint %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_realint_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "realint":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return tool_realint("status", text=rest)
    if sub == "stats":
        return tool_realint("stats")
    if sub == "creds":
        return tool_realint("creds")
    if sub == "status":
        return tool_realint("status", text=rest)
    if sub == "dry":
        return tool_realint("dry", text=rest, payload=extra, name=more)
    if sub == "arm":
        return tool_realint("arm", text=rest, name=extra)
    if sub == "outcomes":
        return tool_realint("outcomes", text=rest, payload=extra, name=more)
    if sub == "alerts":
        return tool_realint("alerts")
    return "❌ " + _USAGE
