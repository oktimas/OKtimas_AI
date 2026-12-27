"""SORMAS — outbreak surveillance contract (repo #361).

Upstream: https://github.com/SORMAS-Foundation/SORMAS-Project
License: **GPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module is an independent implementation of a case/contact JSON
contract for epidemiological summaries.

Ops (offline, deterministic)
    normalize_case(case)      case JSON -> compact record
    epi_summary(cases)        counts by disease / region / classification
    info()

Safety
    * Fully offline; no SORMAS server or credentials needed.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/SORMAS-Foundation/SORMAS-Project"
LICENSE = "GPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-3.0 (2026-12-10); no code copied"
MAX_CASES = 10_000


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _date(value: Any) -> str:
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", _text(value, 40))
    return match.group(1) if match else ""


def normalize_case(item: Any) -> Dict[str, Any]:
    """Normalize a SORMAS case object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("case must be a mapping")
    person = item.get("person") if isinstance(item.get("person"), dict) else {}
    return {
        "uuid": _text(item.get("uuid"), 80),
        "disease": _text(item.get("disease"), 80),
        "case_classification": _text(item.get("caseClassification"), 60),
        "outcome": _text(item.get("outcome"), 60),
        "region": _text(item.get("region", {}).get("caption") if isinstance(item.get("region"), dict) else item.get("region"), 120),
        "district": _text(item.get("district", {}).get("caption") if isinstance(item.get("district"), dict) else item.get("district"), 120),
        "report_date": _date(item.get("reportDate")),
        "person": _text((person.get("firstName") or "") + " " + (person.get("lastName") or ""), 200).strip(),
        "age_years": item.get("ageYears"),
    }


def epi_summary(cases: Any) -> Dict[str, Any]:
    """Epidemiological counts from case records (offline)."""
    if not isinstance(cases, (list, tuple)):
        return {"ok": False, "error": "cases must be a list"}
    by_disease: Dict[str, int] = {}
    by_region: Dict[str, int] = {}
    by_classification: Dict[str, int] = {}
    by_outcome: Dict[str, int] = {}
    total = 0
    for item in list(cases)[:MAX_CASES]:
        try:
            rec = normalize_case(item)
        except Exception:
            continue
        total += 1
        disease = rec["disease"] or "(unknown)"
        by_disease[disease] = by_disease.get(disease, 0) + 1
        region = rec["region"] or "(unknown)"
        by_region[region] = by_region.get(region, 0) + 1
        klass = rec["case_classification"] or "(unknown)"
        by_classification[klass] = by_classification.get(klass, 0) + 1
        outcome = rec["outcome"] or "(unknown)"
        by_outcome[outcome] = by_outcome.get(outcome, 0) + 1
    def top(mapping: Dict[str, int], limit: int = 20) -> List[Dict[str, Any]]:
        return [{"value": k, "count": v}
                for k, v in sorted(mapping.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]]

    return {"ok": True, "total": total, "by_disease": top(by_disease),
            "by_region": top(by_region), "by_classification": top(by_classification),
            "by_outcome": top(by_outcome)}


def info() -> Dict[str, Any]:
    return {
        "number": 361,
        "name": "SORMAS",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["normalize_case", "epi_summary", "info"],
        "native_tools": ["sormas_case", "sormas_summary", "sormas_info"],
        "limits": {"max_cases": MAX_CASES},
        "note": "independent case-JSON contract; GPL-3.0 code not copied",
    }


def tool_case(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "case": normalize_case(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_summary(cases: Any) -> Dict[str, Any]:
    return epi_summary(cases)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "normalize_case", "epi_summary", "info",
           "tool_case", "tool_summary", "tool_info"]
