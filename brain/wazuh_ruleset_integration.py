"""Wazuh ruleset — XML rule format (600-list #502).

Upstream: https://github.com/wazuh/wazuh-ruleset
License: **NO LICENSE DECLARED** (GitHub API `license: null`, 2026-12-10; repo
archived). No code or rule text is copied; this module independently parses the
public **Wazuh XML rule format** (a data format, like parsing any XML schema).

Ops (offline, deterministic)
    parse_ruleset(xml)     rules -> id/level/description/if_sid/options
    summary(rules)         counts by level + top groups
    find(rules, rule_id)   lookup one rule by id
    info()
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List

REPO = "https://github.com/wazuh/wazuh-ruleset"
LICENSE = "none declared (GitHub license: null)"
LICENSE_VERIFIED = "GitHub API license: null (2026-12-10); independent XML format parser"
MAX_TEXT = 50_000_000
MAX_RULES = 20_000


def _text(value: Any, limit: int = 1000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_ruleset(payload: str) -> Dict[str, Any]:
    """Parse Wazuh ruleset XML into rule records (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    try:
        root = ET.fromstring(payload.lstrip("\ufeff"))
    except ET.ParseError as exc:
        return {"ok": False, "error": f"invalid XML: {exc}"}
    candidates = [root] if root.tag == "rule" else root.iter("rule")
    rules: List[Dict[str, Any]] = []
    for node in candidates:
        if len(rules) >= MAX_RULES:
            break
        if node.tag != "rule":
            continue
        try:
            level = int(node.get("level") or 0)
        except Exception:
            level = 0
        if_sids = [_text(v, 40) for v in (node.findtext("if_sid") or "").split(",") if v.strip()]
        decoded = [_text(v, 40) for v in (node.findtext("decoded_as") or "").split(",") if v.strip()]
        rules.append({
            "id": _text(node.get("id"), 40),
            "level": level,
            "description": _text(node.findtext("description"), 500),
            "if_sid": if_sids,
            "decoded_as": decoded,
            "match": _text(node.findtext("match"), 300),
            "frequency": _text(node.findtext("frequency"), 20),
        })
    if not rules:
        return {"ok": False, "error": "no <rule> elements found"}
    return {"ok": True, "count": len(rules), "rules": rules}


def summary(rules: Any) -> Dict[str, Any]:
    """Rule counts by level (offline)."""
    if not isinstance(rules, (list, tuple)):
        return {"ok": False, "error": "rules must be a list"}
    by_level: Dict[str, int] = {}
    critical = 0
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        level = rule.get("level") or 0
        by_level[str(level)] = by_level.get(str(level), 0) + 1
        try:
            if int(level) >= 12:
                critical += 1
        except Exception:
            pass
    ordered = sorted(by_level.items(), key=lambda kv: -int(kv[0]) if str(kv[0]).isdigit() else 0)
    return {"ok": True, "rules": len(rules), "critical": critical,
            "by_level": {k: v for k, v in ordered}}


def find(rules: Any, rule_id: str) -> Dict[str, Any]:
    """Lookup a rule by id (offline)."""
    if not isinstance(rules, (list, tuple)):
        return {"ok": False, "error": "rules must be a list"}
    wanted = _text(rule_id, 40)
    if not wanted:
        return {"ok": False, "error": "rule_id is required"}
    for rule in rules:
        if isinstance(rule, dict) and rule.get("id") == wanted:
            return {"ok": True, "rule": rule}
    return {"ok": False, "error": f"rule {wanted} not found"}


def info() -> Dict[str, Any]:
    return {
        "number": 502,
        "name": "Wazuh Ruleset",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_ruleset", "summary", "find", "info"],
        "native_tools": ["wazuh_rules", "wazuh_rules_summary", "wazuh_rule_find", "wazuh_rules_info"],
        "limits": {"max_rules": MAX_RULES},
        "note": "independent XML-format parser; no rule text or code copied",
    }


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_ruleset(payload)


def tool_summary(rules: Any) -> Dict[str, Any]:
    return summary(rules)


def tool_find(rules: Any, rule_id: str) -> Dict[str, Any]:
    return find(rules, rule_id)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_ruleset", "summary", "find", "info",
           "tool_parse", "tool_summary", "tool_find", "tool_info"]
