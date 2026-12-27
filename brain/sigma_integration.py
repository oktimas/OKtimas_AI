"""Sigma — detection rules engine, native OKTIMAS integration (repo #490).

Upstream: https://github.com/SigmaHQ/sigma
License: **NOASSERTION on GitHub API (rules use the Detection Rule License, DRL)**
— verified 2026-12-10. No rule text or code is copied; this module is an
independent parser/validator for the public Sigma YAML **format** only.

Ops (offline, deterministic)
    parse_rules(text)        multi-document Sigma YAML -> normalized rules
    validate_rule(rule)      required fields + detection structure checks
    summarize(rules)         counts by level / status / logsource product
    info()

Safety
    * Fully offline; yaml.safe_load only (no arbitrary objects).
    * Input caps (2 MB, 1,000 rules); errors -> {"ok": False}.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/SigmaHQ/sigma"
LICENSE = "DRL (Detection Rule License) — no rule/code copied"
MAX_TEXT = 2_000_000
MAX_RULES = 1_000
LEVELS = ("informational", "low", "medium", "high", "critical")


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _normalize(doc: Dict[str, Any]) -> Dict[str, Any]:
    logsource = doc.get("logsource") if isinstance(doc.get("logsource"), dict) else {}
    detection = doc.get("detection") if isinstance(doc.get("detection"), dict) else {}
    tags = doc.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    return {
        "title": _text(doc.get("title"), 300),
        "id": _text(doc.get("id"), 60),
        "level": _text(doc.get("level"), 20).lower(),
        "status": _text(doc.get("status"), 20).lower(),
        "description": _text(doc.get("description"), 600),
        "logsource_product": _text(logsource.get("product"), 60),
        "logsource_service": _text(logsource.get("service"), 60),
        "detection_keys": sorted(str(k) for k in detection.keys())[:20],
        "has_condition": "condition" in detection,
        "tags": [_text(t, 80) for t in tags][:20],
        "references": len(doc.get("references") or []),
    }


def parse_rules(payload: str) -> Dict[str, Any]:
    """Parse multi-document Sigma YAML into normalized rules (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    try:
        import yaml  # type: ignore
    except Exception as exc:  # pragma: no cover
        return {"ok": False, "error": f"PyYAML missing: {exc}"}
    rules: List[Dict[str, Any]] = []
    skipped = 0
    try:
        for doc in yaml.safe_load_all(payload):
            if not isinstance(doc, dict):
                skipped += 1
                continue
            rules.append(_normalize(doc))
            if len(rules) >= MAX_RULES:
                break
    except Exception as exc:
        return {"ok": False, "error": f"invalid YAML: {exc}"}
    return {"ok": True, "count": len(rules), "skipped": skipped, "rules": rules}


def validate_rule(rule: Any) -> Dict[str, Any]:
    """Validate a normalized rule's required fields (offline)."""
    if not isinstance(rule, dict):
        return {"ok": False, "error": "rule must be a mapping"}
    problems: List[str] = []
    if not _text(rule.get("title"), 300):
        problems.append("missing title")
    if not _text(rule.get("id"), 60):
        problems.append("missing id")
    level = _text(rule.get("level"), 20).lower()
    if level and level not in LEVELS:
        problems.append(f"unknown level: {level}")
    if "detection" not in rule and "detection_keys" not in rule:
        problems.append("missing detection")
    if "detection_keys" in rule and not rule.get("has_condition"):
        problems.append("detection has no condition")
    if problems:
        return {"ok": False, "problems": problems}
    return {"ok": True, "title": _text(rule.get("title"), 300),
            "level": level or "medium"}


def summarize(rules: Any) -> Dict[str, Any]:
    """Count rules by level/status/product (offline)."""
    if not isinstance(rules, (list, tuple)):
        return {"ok": False, "error": "rules must be a list"}
    by_level: Dict[str, int] = {}
    by_status: Dict[str, int] = {}
    by_product: Dict[str, int] = {}
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        level = _text(rule.get("level"), 20).lower() or "unknown"
        by_level[level] = by_level.get(level, 0) + 1
        status = _text(rule.get("status"), 20).lower() or "unknown"
        by_status[status] = by_status.get(status, 0) + 1
        product = _text(rule.get("logsource_product"), 60) or "(none)"
        by_product[product] = by_product.get(product, 0) + 1
    return {"ok": True, "total": len(rules), "by_level": by_level,
            "by_status": by_status, "by_product": by_product}


def info() -> Dict[str, Any]:
    return {
        "number": 490,
        "name": "Sigma",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": "NOASSERTION (DRL for rules) 2026-12-10; format parser only",
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_rules", "validate_rule", "summarize", "info"],
        "native_tools": ["sigma_parse", "sigma_validate", "sigma_summary", "sigma_info"],
        "limits": {"max_rules": MAX_RULES},
        "note": "independent YAML-format parser; no Sigma rule text copied",
    }


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_rules(payload)


def tool_validate(rule: Any) -> Dict[str, Any]:
    return validate_rule(rule)


def tool_summary(rules: Any) -> Dict[str, Any]:
    return summarize(rules)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "LEVELS", "parse_rules", "validate_rule",
           "summarize", "info", "tool_parse", "tool_validate", "tool_summary", "tool_info"]
