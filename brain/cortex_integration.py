"""Cortex — observable analysis contract (600-list #471).

Upstream: https://github.com/TheHive-Project/Cortex
License: **AGPL-3.0** (verified via GitHub API 2026-12-10). No code is copied;
this module independently builds/parses Cortex analyzer job payloads.

Ops (offline, deterministic)
    analyze_payload(data_type, data, analyzer_id, tlp)   run-analyzer body
    normalize_report(report)                            report -> record
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/TheHive-Project/Cortex"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"
DATA_TYPES = ("ip", "domain", "url", "fqdn", "hash", "md5", "sha1", "sha256",
              "mail", "filename", "registry", "other")


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def analyze_payload(data_type: str, data: str, analyzer_id: str = "",
                    tlp: Any = 2) -> Dict[str, Any]:
    """Build a Cortex analyze-observable payload (offline)."""
    kind = _text(data_type, 40).lower()
    value = _text(data, 400)
    if kind not in DATA_TYPES:
        return {"ok": False, "error": f"data_type must be one of {DATA_TYPES}"}
    if not value:
        return {"ok": False, "error": "data is required"}
    try:
        tlp_level = int(tlp)
    except Exception:
        return {"ok": False, "error": "tlp must be 0..3"}
    if tlp_level not in (0, 1, 2, 3):
        return {"ok": False, "error": "tlp must be 0..2..3"}
    payload: Dict[str, Any] = {"data": value, "dataType": kind, "tlp": tlp_level}
    if analyzer_id:
        payload["analyzerId"] = _text(analyzer_id, 120)
    return {"ok": True, "payload": payload,
            "endpoint": "/api/analyzer/%s/run" % (analyzer_id or "{id}")}


def normalize_report(item: Any) -> Dict[str, Any]:
    """Normalize a Cortex analysis report (offline)."""
    if not isinstance(item, dict):
        raise ValueError("report must be a mapping")
    taxonomies = item.get("taxonomies") if isinstance(item.get("taxonomies"), list) else []
    summary = item.get("summary") if isinstance(item.get("summary"), dict) else {}
    analyzer = item.get("analyzer") if isinstance(item.get("analyzer"), dict) else {}
    analyzer_name = _text(item.get("analyzerName") or analyzer.get("name"), 200)
    levels: Dict[str, int] = {}
    rows: List[Dict[str, Any]] = []
    for tax in taxonomies:
        if not isinstance(tax, dict):
            continue
        level = _text(tax.get("level"), 40).lower() or "info"
        levels[level] = levels.get(level, 0) + 1
        rows.append({"namespace": _text(tax.get("namespace"), 120),
                     "level": level,
                     "value": _text(tax.get("value"), 200),
                     "predicate": _text(tax.get("predicate"), 200)})
    return {
        "report_id": _text(item.get("id") or item.get("_id"), 80),
        "status": _text(item.get("status"), 40),
        "analyzer": analyzer_name,
        "taxonomies": rows[:50],
        "levels": levels,
        "summary_up": int(summary.get("up") or 0),
        "summary_down": int(summary.get("down") or 0),
        "summary_total": int(summary.get("taxonomies") or len(rows)),
    }


def info() -> Dict[str, Any]:
    return {
        "number": 471,
        "name": "Cortex",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["analyze_payload", "normalize_report", "info"],
        "native_tools": ["cortex_analyze", "cortex_report", "cortex_info"],
        "data_types": list(DATA_TYPES),
        "note": "independent analyzer-job contract; AGPL code not copied",
    }


def tool_analyze(data_type: str, data: str, analyzer_id: str = "",
                 tlp: Any = 2) -> Dict[str, Any]:
    return analyze_payload(data_type, data, analyzer_id, tlp)


def tool_report(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "report": normalize_report(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "DATA_TYPES", "analyze_payload", "normalize_report",
           "info", "tool_analyze", "tool_report", "tool_info"]
