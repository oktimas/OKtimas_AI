"""OpenFDA — drug label / adverse event JSON (600-list #394).

Upstream: https://github.com/FDA/openfda
License: **CC0-1.0** (public domain dedication, verified via GitHub API
2026-12-19). No code copied; independent parser for the public openFDA JSON
response envelope (`meta` + `results`).

Ops (offline, deterministic)
    parse_label(payload)        drug label results -> compact records
    parse_adverse(payload)      adverse event reports -> counts
    info()
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/FDA/openfda"
LICENSE = "CC0-1.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == CC0-1.0 (2026-12-19)"
MAX_TEXT = 20_000_000
MAX_RESULTS = 5_000


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _first(value: Any, limit: int = 500) -> str:
    """openFDA openfda fields are usually arrays — take the first element."""
    if isinstance(value, (list, tuple)):
        return _text(value[0], limit) if value else ""
    return _text(value, limit)


def _results(payload: Any) -> Dict[str, Any]:
    if isinstance(payload, str):
        if len(payload) > MAX_TEXT:
            return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if isinstance(data, list):
        return {"ok": True, "meta": {}, "results": data}
    if not isinstance(data, dict):
        return {"ok": False, "error": "payload must be an object or list"}
    results = data.get("results")
    if not isinstance(results, list):
        return {"ok": False, "error": "payload has no results list"}
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    return {"ok": True, "meta": meta, "results": results}


def parse_label(payload: Any) -> Dict[str, Any]:
    """Parse openFDA drug-label results (offline)."""
    parsed = _results(payload)
    if not parsed.get("ok"):
        return parsed
    labels: List[Dict[str, Any]] = []
    for item in parsed["results"][:MAX_RESULTS]:
        if not isinstance(item, dict):
            continue
        openfda = item.get("openfda") if isinstance(item.get("openfda"), dict) else {}
        labels.append({
            "id": _text(item.get("id"), 120),
            "brand_name": _first(openfda.get("brand_name") or item.get("brand_name"), 200),
            "generic_name": _first(openfda.get("generic_name"), 200),
            "manufacturer": _first(openfda.get("manufacturer_name"), 200),
            "indications_chars": len(_text(item.get("indications_and_usage"), 20000)),
            "warnings_chars": len(_text(item.get("warnings"), 20000)),
            "dosage_chars": len(_text(item.get("dosage_and_administration"), 20000)),
            "routes": [_text(r, 80) for r in (openfda.get("route") or [])][:10],
            "product_types": [_text(r, 40) for r in (openfda.get("product_type") or [])][:5],
        })
    return {"ok": True, "count": len(labels),
            "total": (parsed["meta"].get("results") or {}).get("total")
            if isinstance(parsed["meta"].get("results"), dict) else len(labels),
            "labels": labels}


def parse_adverse(payload: Any) -> Dict[str, Any]:
    """Parse openFDA adverse-event reports into reaction counts (offline)."""
    parsed = _results(payload)
    if not parsed.get("ok"):
        return parsed
    reports: List[Dict[str, Any]] = []
    reactions: Dict[str, int] = {}
    serious = 0
    for item in parsed["results"][:MAX_RESULTS]:
        if not isinstance(item, dict):
            continue
        patient = item.get("patient") if isinstance(item.get("patient"), dict) else {}
        drugs = patient.get("drug") if isinstance(patient.get("drug"), list) else []
        rxns = patient.get("reaction") if isinstance(patient.get("reaction"), list) else []
        names = [_text(d.get("medicinalproduct"), 200) for d in drugs[:5] if isinstance(d, dict)]
        rxn_names: List[str] = []
        for r in rxns[:10]:
            if isinstance(r, dict):
                term = _text(r.get("reactionmeddrapt"), 120).lower()
                if term:
                    rxn_names.append(term)
                    reactions[term] = reactions.get(term, 0) + 1
        if item.get("serious") in (1, "1", True):
            serious += 1
        reports.append({"safetyreportid": _text(item.get("safetyreportid"), 80),
                        "serious": item.get("serious") in (1, "1", True),
                        "drugs": names, "reactions": rxn_names})
    top = [{"reaction": k, "count": v}
           for k, v in sorted(reactions.items(), key=lambda kv: (-kv[1], kv[0]))[:20]]
    return {"ok": True, "reports": len(reports), "serious": serious,
            "top_reactions": top, "sample": reports[:50]}


def info() -> Dict[str, Any]:
    return {
        "number": 394,
        "name": "OpenFDA",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_label", "parse_adverse", "info"],
        "native_tools": ["openfda_label", "openfda_adverse", "openfda_info"],
        "limits": {"max_results": MAX_RESULTS},
        "note": "independent openFDA JSON-envelope parser; data is CC0",
    }


def tool_label(payload: Any) -> Dict[str, Any]:
    return parse_label(payload)


def tool_adverse(payload: Any) -> Dict[str, Any]:
    return parse_adverse(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_label", "parse_adverse", "info",
           "tool_label", "tool_adverse", "tool_info"]
