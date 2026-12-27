"""Missing capability fill — proactive triggers, plugin store, deploy planner.

All local-first, offline, audit-backed, dry-run by default. No live deploy,
no external install, no network — ready-but-gated like the other layers.

  * ProactiveEngine — event rules -> conditional actions (dry-run default)
  * PluginStore    — local plugin manifests + discovery + capability registry
  * DeployPlanner  — target configs, ordered steps, rollback plan, audit

Commands (`gaps ...`): check | triggers | trigger add|list|fire | plugins |
plugin add|get|enable|disable | deploy plan|targets|dry-run | audit [n]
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
_STATE = _DATA_DIR / "capability_gaps_state.json"
_AUDIT = _DATA_DIR / "capability_gaps_audit.jsonl"

_USAGE = ("gaps: check | triggers | trigger add|list|fire | plugins | "
          "plugin add|get|enable|disable | deploy plan|targets|dry-run | audit")


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_GAPS_STATE")
    return Path(p) if p else _STATE


def blank() -> Dict[str, Any]:
    return {"version": VERSION, "triggers": {}, "plugins": {},
            "deploy_targets": {}, "events": [], "created": time.time()}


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
        AuditLog(_AUDIT, "hassan").record(tool="capability_gaps", arguments=args,
                                         decision="ok", status="ok", risk="low",
                                         detail=op)
    except Exception:
        pass


# ── proactive engine ────────────────────────────────────────────────────────
EVENT_TYPES = ("file_change", "timer", "user_command", "llm_result", "test_fail")


def trigger_add(name: str, event: str, action: str,
                condition: str = "") -> Dict[str, Any]:
    n = str(name or "").strip()
    e = str(event or "").strip().casefold()
    if len(n) < 2 or e not in EVENT_TYPES or len(str(action or "")) < 2:
        return {"ok": False, "error": "name/event/action invalid"}
    s = load()
    s["triggers"][n] = {"id": uuid.uuid4().hex[:10], "event": e,
                        "action": str(action)[:500], "condition": condition[:200],
                        "enabled": True, "fired": 0, "created": time.time()}
    save(s)
    audit("trigger_add", {"name": n, "event": e})
    return {"ok": True, "name": n}


def trigger_list() -> List[Dict[str, Any]]:
    s = load()
    return [{"name": k, **v} for k, v in s["triggers"].items()]


def trigger_fire(event: str, context: str = "",
                 confirm: str = "") -> Dict[str, Any]:
    e = str(event or "").strip().casefold()
    s = load()
    rows = []
    for name, t in s["triggers"].items():
        if not t.get("enabled") or t.get("event") != e:
            continue
        cond = t.get("condition", "")
        if cond and cond.casefold() not in str(context).casefold():
            continue
        t["fired"] += 1
        rows.append({"trigger": name, "action": t["action"],
                     "executed": confirm.casefold() == "yes"})
    s["events"].append({"event": e, "context": context[:300],
                        "ts": time.time(), "matched": len(rows)})
    s["events"] = s["events"][-200:]
    save(s)
    audit("trigger_fire", {"event": e, "matched": len(rows)})
    return {"ok": True, "event": e, "matched": rows,
            "mode": "executed" if confirm.casefold() == "yes" else "dry-run"}


# ── plugin store ────────────────────────────────────────────────────────────
PLUGIN_KINDS = ("tool", "skill", "server", "adapter")


def plugin_add(name: str, kind: str = "tool", manifest: str = "") -> Dict[str, Any]:
    n = str(name or "").strip()
    k = str(kind or "tool").casefold()
    if len(n) < 2 or k not in PLUGIN_KINDS:
        return {"ok": False, "error": "name/kind invalid"}
    s = load()
    s["plugins"][n] = {"id": uuid.uuid4().hex[:10], "kind": k,
                       "manifest": manifest[:2000], "enabled": False,
                       "created": time.time()}
    save(s)
    audit("plugin_add", {"name": n, "kind": k})
    return {"ok": True, "name": n}


def plugin_set(name: str, enabled: bool) -> Dict[str, Any]:
    s = load()
    p = s["plugins"].get(str(name))
    if not p:
        return {"ok": False, "error": "unknown plugin"}
    p["enabled"] = bool(enabled)
    save(s)
    audit("plugin_set", {"name": name, "enabled": bool(enabled)})
    return {"ok": True, "name": name, "enabled": p["enabled"]}


def plugin_list() -> List[Dict[str, Any]]:
    return [{"name": k, **v} for k, v in load()["plugins"].items()]


# ── deploy planner ──────────────────────────────────────────────────────────
DEPLOY_TARGETS = ("local", "docker", "github_actions", "cloud_stub")


def deploy_target(name: str, config: str = "") -> Dict[str, Any]:
    n = str(name or "").strip().casefold()
    if n not in DEPLOY_TARGETS:
        return {"ok": False, "error": "unknown target"}
    s = load()
    s["deploy_targets"][n] = {"config": config[:1000], "ts": time.time()}
    save(s)
    return {"ok": True, "target": n}


def deploy_plan(goal: str = "") -> Dict[str, Any]:
    steps = [
        {"step": 1, "name": "verify", "action": "run health gate + full tests"},
        {"step": 2, "name": "snapshot", "action": "git checkpoint + backup"},
        {"step": 3, "name": "canary", "action": "deploy to limited scope"},
        {"step": 4, "name": "observe", "action": "check health for 10 minutes"},
        {"step": 5, "name": "promote", "action": "full rollout after approval"},
        {"step": 6, "name": "rollback", "action": "restore snapshot on regression"},
    ]
    return {"ok": True, "goal": str(goal or "")[:200], "steps": steps,
            "mode": "PLAN ONLY — no deploy performed"}


# ── bridge ──────────────────────────────────────────────────────────────────
def stats() -> Dict[str, Any]:
    s = load()
    return {"version": VERSION, "triggers": len(s["triggers"]),
            "plugins": len(s["plugins"]),
            "deploy_targets": len(s["deploy_targets"]),
            "events": len(s["events"]), "state": str(state_path())}


def check_view() -> str:
    g = stats()
    return ("🧠 CAPABILITY GAPS " + VERSION + "\n"
            "   triggers=%s plugins=%s targets=%s events=%s\n   %s" %
            (g["triggers"], g["plugins"], g["deploy_targets"], g["events"],
             _USAGE))


def tool_gaps(op: str = "check", text: str = "", payload: str = "",
              name: str = "") -> str:
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "triggers":
            return json.dumps(trigger_list(), indent=2, ensure_ascii=False)
        if o == "trigger":
            sub = text.casefold() or "list"
            if sub == "add":
                parts = payload.split("|", 2)
                return "✅ " + json.dumps(trigger_add(
                    parts[0] if parts else "", parts[1] if len(parts) > 1 else "",
                    parts[2] if len(parts) > 2 else "", name), ensure_ascii=False)
            if sub == "fire":
                return "✅ " + json.dumps(trigger_fire(name, payload),
                                          ensure_ascii=False)
            return json.dumps(trigger_list(), indent=2, ensure_ascii=False)
        if o == "plugins":
            return json.dumps(plugin_list(), indent=2, ensure_ascii=False)
        if o == "plugin":
            sub = text.casefold()
            if sub == "add":
                return "✅ " + json.dumps(plugin_add(name, payload or "tool"),
                                          ensure_ascii=False)
            if sub in ("enable", "disable"):
                return "✅ " + json.dumps(plugin_set(name, sub == "enable"),
                                          ensure_ascii=False)
            return json.dumps(plugin_list(), indent=2, ensure_ascii=False)
        if o == "deploy":
            sub = text.casefold() or "plan"
            if sub == "targets":
                return json.dumps(list(DEPLOY_TARGETS), indent=2)
            if sub == "plan":
                return json.dumps(deploy_plan(payload), indent=2,
                                  ensure_ascii=False)
            if sub == "dry-run":
                r = deploy_plan(payload)
                r["dry_run"] = True
                return "✅ " + json.dumps(r, ensure_ascii=False)
            return "❌ deploy: plan|targets|dry-run"
        if o == "audit":
            rows = _AUDIT.read_text(encoding="utf-8").splitlines()[
                -max(1, min(int(text or 20), 100)):] if _AUDIT.exists() else []
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ gaps %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_gaps_command(text: str, raw: str = ""):
    parts = str(text or "").strip().split(maxsplit=4)
    if not parts or parts[0].casefold() != "gaps":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "stats", "triggers", "plugins"):
        return tool_gaps(sub if sub != "" else "check")
    if sub == "trigger":
        return tool_gaps("trigger", text=rest, payload=extra, name=more)
    if sub == "plugin":
        return tool_gaps("plugin", text=rest, payload=extra, name=more)
    if sub == "deploy":
        return tool_gaps("deploy", text=rest, payload=extra)
    if sub == "audit":
        return tool_gaps("audit", text=rest or "20")
    return "❌ " + _USAGE
