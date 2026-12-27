"""JPlag — plagiarism report contract (repo #595).

Upstream: https://github.com/jplag/JPlag
License: **GPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module is an independent parser for JPlag's public JSON report
format (the output data), which OKTIMAS analyses offline.

Ops (offline, deterministic)
    parse_report(payload)          JPlag JSON report -> similarity pairs
    top_pairs(pairs, threshold, limit)   most similar submission pairs
    info()

Safety
    * Fully offline; JPlag itself (Java) is NOT required.
    * Input caps (5 MB, 10,000 pairs); errors -> {"ok": False}.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/jplag/JPlag"
LICENSE = "GPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-3.0 (2026-12-10); report parser only"
MAX_TEXT = 5_000_000
MAX_PAIRS = 10_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _ratio(value: Any) -> float:
    try:
        v = float(value)
    except Exception:
        return 0.0
    if v > 1.0:  # some reports use percent
        v = v / 100.0
    return round(max(0.0, min(v, 1.0)), 6)


def parse_report(payload: Any) -> Dict[str, Any]:
    """Parse a JPlag JSON report into similarity pairs (offline)."""
    if isinstance(payload, str):
        if len(payload) > MAX_TEXT:
            return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if not isinstance(data, dict):
        return {"ok": False, "error": "report must be an object"}
    raw_pairs = data.get("similarities") or data.get("comparisons") or []
    if not isinstance(raw_pairs, list):
        return {"ok": False, "error": "similarities must be a list"}
    pairs: List[Dict[str, Any]] = []
    for item in raw_pairs[:MAX_PAIRS]:
        if not isinstance(item, dict):
            continue
        first = _text(item.get("first_submission") or item.get("first"), 200)
        second = _text(item.get("second_submission") or item.get("second"), 200)
        sims = item.get("similarities") if isinstance(item.get("similarities"), dict) else {}
        avg = _ratio(item.get("average_similarity") or item.get("average") or
                     (max(sims.values()) if sims else 0))
        pairs.append({"first": first, "second": second,
                      "average_similarity": avg,
                      "metrics": {_text(k, 60): _ratio(v) for k, v in list(sims.items())[:20]}})
    pairs.sort(key=lambda p: (-p["average_similarity"], p["first"], p["second"]))
    return {"ok": True, "count": len(pairs),
            "submissions": len(data.get("submission_folder_path") or []),
            "pairs": pairs}


def top_pairs(pairs: Any, threshold: float = 0.5, limit: int = 20) -> Dict[str, Any]:
    """Filter pairs above a similarity threshold (offline)."""
    if not isinstance(pairs, (list, tuple)):
        return {"ok": False, "error": "pairs must be a list"}
    try:
        cut = float(threshold)
    except Exception:
        return {"ok": False, "error": "threshold must be a number"}
    cap = max(1, min(int(limit or 20), 200))
    hits = [p for p in pairs if isinstance(p, dict) and float(p.get("average_similarity") or 0) >= cut]
    hits.sort(key=lambda p: -float(p.get("average_similarity") or 0))
    return {"ok": True, "threshold": cut, "count": len(hits), "pairs": hits[:cap]}


def info() -> Dict[str, Any]:
    return {
        "number": 595,
        "name": "JPlag",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_report", "top_pairs", "info"],
        "native_tools": ["jplag_parse", "jplag_top", "jplag_info"],
        "limits": {"max_pairs": MAX_PAIRS},
        "note": "independent JSON-report parser; GPL-3.0 code not copied",
    }


def tool_parse(payload: Any) -> Dict[str, Any]:
    return parse_report(payload)


def tool_top(pairs: Any, threshold: float = 0.5, limit: int = 20) -> Dict[str, Any]:
    return top_pairs(pairs, threshold, limit)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_report", "top_pairs", "info",
           "tool_parse", "tool_top", "tool_info"]
