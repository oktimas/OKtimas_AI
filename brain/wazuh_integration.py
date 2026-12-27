"""Wazuh — SIEM alert contract (repo #468).

Upstream: https://github.com/wazuh/wazuh
License: **NOASSERTION on GitHub API** (Wazuh ships GPL-2.0 + exceptions in-tree)
— verified 2026-12-10. No code is copied; this module independently parses the
public alert JSON shape produced by Wazuh managers.

Ops (offline, deterministic)
    normalize_alert(alert)      alert JSON -> compact record
    triage(alerts)              severity counts, top rules, top MITRE techniques
    info()

Safety
    * Fully offline; no manager/API key needed.
    * Input caps (10,000 alerts); errors -> {"ok": False}.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/wazuh/wazuh"
LICENSE = "NOASSERTION (GPL-2.0 + exceptions in-tree)"
LICENSE_VERIFIED = "GitHub API NOASSERTION 2026-12-10; independent parser, no code copied"
MAX_ALERTS = 10_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def normalize_alert(item: Any) -> Dict[str, Any]:
    """Normalize a Wazuh alert object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("alert must be a mapping")
    rule = item.get("rule") if isinstance(item.get("rule"), dict) else {}
    agent = item.get("agent") if isinstance(item.get("agent"), dict) else {}
    mitre = rule.get("mitre") if isinstance(rule.get("mitre"), dict) else {}
    techniques = mitre.get("technique") or mitre.get("id") or []
    if isinstance(techniques, str):
        techniques = [techniques]
    try:
        level = int(rule.get("level") or 0)
    except Exception:
        level = 0
    return {
        "id": _text(item.get("id"), 80),
        "timestamp": _text(item.get("timestamp"), 40),
        "rule_id": _text(rule.get("id"), 40),
        "level": level,
        "description": _text(rule.get("description"), 300),
        "groups": [_text(g, 60) for g in (rule.get("groups") or [])][:10],
        "agent": _text(agent.get("name") or agent.get("id"), 120),
        "srcip": _text((item.get("data") or {}).get("srcip") if isinstance(item.get("data"), dict) else "", 60),
        "mitre": [_text(t, 40) for t in techniques][:10],
    }


def triage(alerts: Any) -> Dict[str, Any]:
    """Severity counts + top rules / techniques / agents (offline)."""
    if not isinstance(alerts, (list, tuple)):
        return {"ok": False, "error": "alerts must be a list"}
    total = 0
    by_level: Dict[str, int] = {}
    by_rule: Dict[str, int] = {}
    by_technique: Dict[str, int] = {}
    by_agent: Dict[str, int] = {}
    critical = 0
    for item in list(alerts)[:MAX_ALERTS]:
        try:
            rec = normalize_alert(item)
        except Exception:
            continue
        total += 1
        level = rec["level"]
        by_level[str(level)] = by_level.get(str(level), 0) + 1
        if level >= 12:
            critical += 1
        desc = rec["description"] or "(no description)"
        by_rule[desc] = by_rule.get(desc, 0) + 1
        for tech in rec["mitre"]:
            by_technique[tech] = by_technique.get(tech, 0) + 1
        agent = rec["agent"] or "(unknown)"
        by_agent[agent] = by_agent.get(agent, 0) + 1

    def top(mapping: Dict[str, int], limit: int = 15) -> List[Dict[str, Any]]:
        return [{"value": k, "count": v}
                for k, v in sorted(mapping.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]]

    return {"ok": True, "total": total, "critical": critical,
            "by_level": by_level, "top_rules": top(by_rule),
            "top_techniques": top(by_technique), "top_agents": top(by_agent)}


def info() -> Dict[str, Any]:
    return {
        "number": 468,
        "name": "Wazuh",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["normalize_alert", "triage", "info"],
        "native_tools": ["wazuh_alert", "wazuh_triage", "wazuh_info"],
        "limits": {"max_alerts": MAX_ALERTS},
        "note": "independent alert-contract parser; no Wazuh code copied",
    }


def tool_alert(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "alert": normalize_alert(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_triage(alerts: Any) -> Dict[str, Any]:
    return triage(alerts)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "normalize_alert", "triage", "info",
           "tool_alert", "tool_triage", "tool_info"]
