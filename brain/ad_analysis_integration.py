"""Active Directory graph/export analysis for OKTIMAS — rows #448 (BloodHound) & #449 (SharpHound).

Defensive analysis only: BloodHound / SharpHound JSON exports ko offline
parse karke AD hygiene findings nikalta hai (kerberoastable, AS-REP roastable,
unconstrained delegation, stale/disabled accounts etc.). Koi active attack ya
network exploitation nahi — sirf exported data ka analysis.

Facts (BloodHound/SharpHound JSON export shape):
* Export files: ``users.json``, ``groups.json``, ``computers.json``,
  ``domains.json`` (also combined JSON arrays).
* Each record: ``{"ObjectType": "User"|"Group"|"Computer"|"Domain",
  "ObjectIdentifier": "S-1-5-...", "Properties": {"name": ..., "enabled": bool,
  "hasspn": bool, "dontreqpreauth": bool, "unconstraineddelegation": bool,
  "admincount": bool, "pwdlastset": ..., "lastlogon": ..., ...}, "Aces": [...],
  "Sessions": [...]}``.
* (Some exports wrap the list as ``{"data": [...]}`` — both supported.)

Safety
------
* Import never blocked; pure Python (no network, no subprocess).
* Ye module kisi system se connect nahi karta — sirf provided export records par kaam karta hai.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Iterable, Mapping

_logger = logging.getLogger("oktimas.ad_analysis")


def is_ad_analysis_available() -> bool:
    return True


def _records(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, Mapping):
        for key in ("data", "records", "objects"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            data = [data]
    if not isinstance(data, list):
        return []
    return [row for row in data if isinstance(row, Mapping)]


def _props(record: Mapping[str, Any]) -> Mapping[str, Any]:
    props = record.get("Properties")
    if isinstance(props, Mapping):
        return props
    if isinstance(record.get("attributes"), Mapping):
        return record["attributes"]
    return record


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    return str(value or "").strip().lower() in ("true", "1", "yes", "y")


def bloodhound_summarize(data: Any) -> dict[str, Any]:
    """Summarise BloodHound/SharpHound export records by ObjectType."""
    rows = _records(data)
    counts: dict[str, int] = {}
    for rec in rows:
        otype = str(rec.get("ObjectType") or rec.get("object_type")
                    or rec.get("type") or "Unknown")
        counts[otype] = counts.get(otype, 0) + 1
    return {"ok": True, "total": len(rows), "counts": counts}


def bloodhound_find_kerberoastable(data: Any) -> dict[str, Any]:
    """Users with SPN (hasspn=true) — Kerberoasting exposure (defensive)."""
    out = []
    for rec in _records(data):
        props = _props(rec)
        if _truthy(props.get("hasspn")):
            out.append({"name": props.get("name", ""),
                        "samaccountname": props.get("samaccountname", ""),
                        "enabled": _truthy(props.get("enabled", True)),
                        "spn": props.get("serviceprincipalnames", "")})
    return {"ok": True, "count": len(out), "findings": out}


def bloodhound_find_asrep_roastable(data: Any) -> dict[str, Any]:
    """Users with DONT_REQ_PREAUTH (dontreqpreauth=true)."""
    out = []
    for rec in _records(data):
        props = _props(rec)
        if _truthy(props.get("dontreqpreauth")):
            out.append({"name": props.get("name", ""),
                        "samaccountname": props.get("samaccountname", ""),
                        "enabled": _truthy(props.get("enabled", True))})
    return {"ok": True, "count": len(out), "findings": out}


def bloodhound_find_unconstrained_delegation(data: Any) -> dict[str, Any]:
    """Accounts/computers with unconstrained delegation (high risk)."""
    out = []
    for rec in _records(data):
        props = _props(rec)
        if _truthy(props.get("unconstraineddelegation")):
            out.append({"name": props.get("name", ""),
                        "object_type": rec.get("ObjectType", ""),
                        "enabled": _truthy(props.get("enabled", True))})
    return {"ok": True, "count": len(out), "findings": out}


def bloodhound_find_privileged(data: Any) -> dict[str, Any]:
    """Records flagged admincount=true (privileged accounts)."""
    out = []
    for rec in _records(data):
        props = _props(rec)
        if _truthy(props.get("admincount")):
            out.append({"name": props.get("name", ""),
                        "object_type": rec.get("ObjectType", ""),
                        "enabled": _truthy(props.get("enabled", True))})
    return {"ok": True, "count": len(out), "findings": out}


def bloodhound_analyze_export(path_or_text: Any) -> dict[str, Any]:
    """Analyze a BloodHound JSON export file (path) or raw JSON string/dict."""
    data = path_or_text
    if isinstance(path_or_text, str):
        text = path_or_text.strip()
        if os.path.isfile(text):
            try:
                with open(text, encoding="utf-8") as fh:
                    data = json.load(fh)
            except Exception as exc:
                return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
        else:
            try:
                data = json.loads(text)
            except Exception as exc:
                return {"ok": False, "error": f"not a file or valid JSON: {type(exc).__name__}"}
    summary = bloodhound_summarize(data)
    return {"ok": True, "summary": summary["counts"],
            "kerberoastable": bloodhound_find_kerberoastable(data),
            "asrep_roastable": bloodhound_find_asrep_roastable(data),
            "unconstrained_delegation": bloodhound_find_unconstrained_delegation(data),
            "privileged": bloodhound_find_privileged(data)}


def bloodhound_analyze_directory(directory: str) -> dict[str, Any]:
    """Analyze a directory of SharpHound JSON files (users/groups/computers/domains)."""
    directory = str(directory or "").strip()
    if not directory or not os.path.isdir(directory):
        return {"ok": False, "error": "directory not found"}
    merged: list[dict[str, Any]] = []
    files: list[str] = []
    for name in sorted(os.listdir(directory)):
        if not name.lower().endswith(".json"):
            continue
        path = os.path.join(directory, name)
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception:
            continue
        rows = _records(data)
        if rows:
            files.append(name)
            merged.extend(rows)
    result = bloodhound_analyze_export(merged)
    result["files"] = files
    return result


def bloodhound_get_info() -> dict[str, Any]:
    return {
        "name": "BloodHound / SharpHound export analysis (defensive)",
        "repos": {"bloodhound": "https://github.com/SpecterOps/BloodHound",
                  "sharphound": "https://github.com/SpecterOps/SharpHound"},
        "license": "clean-room offline analyzer (no upstream code copied)",
        "available": True,
        "capabilities": [
            "is_ad_analysis_available",
            "bloodhound_summarize",
            "bloodhound_find_kerberoastable",
            "bloodhound_find_asrep_roastable",
            "bloodhound_find_unconstrained_delegation",
            "bloodhound_find_privileged",
            "bloodhound_analyze_export",
            "bloodhound_analyze_directory",
        ],
    }


__all__ = [
    "is_ad_analysis_available",
    "bloodhound_summarize",
    "bloodhound_find_kerberoastable",
    "bloodhound_find_asrep_roastable",
    "bloodhound_find_unconstrained_delegation",
    "bloodhound_find_privileged",
    "bloodhound_analyze_export",
    "bloodhound_analyze_directory",
    "bloodhound_get_info",
]
