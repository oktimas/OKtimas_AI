"""FDS — Fire Dynamics Simulator input files (600-list #313).

Upstream: https://github.com/firemodels/fds
License: **NOASSERTION on GitHub API** (custom NIST/FDS license in-tree) —
verified 2026-12-16. No Fortran code is copied; this module independently parses
the public FDS **namelist input** format (`&MESH IJK=... /`, `&TIME T_END=... /`).

Ops (offline, deterministic)
    parse_input(text)   namelist records -> records dict + summary
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/firemodels/fds"
LICENSE = "NOASSERTION (NIST/FDS license in-tree)"
LICENSE_VERIFIED = "GitHub API NOASSERTION 2026-12-16; independent parser"
MAX_TEXT = 5_000_000
KNOWN = ("HEAD", "TIME", "MESH", "SURF", "OBST", "VENT", "REAC", "MATL", "DEVC",
         "PROP", "RADI", "DUMP", "MISC", "TAIL", "SPEC", "PART")


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def _split_params(body: str) -> Dict[str, Any]:
    params: Dict[str, Any] = {}
    current_key = ""
    for chunk in re.split(r",", body):
        piece = chunk.strip()
        if not piece:
            continue
        if "=" in piece:
            key, _, value = piece.partition("=")
            current_key = _text(key, 60).upper()
            params[current_key] = _smart(value)
        elif current_key:
            # continuation of an array value (e.g. IJK grid lists)
            prev = params.get(current_key)
            if isinstance(prev, list):
                prev.append(_smart(piece))
            else:
                params[current_key] = [prev, _smart(piece)] if prev is not None else [_smart(piece)]
    return params


def _smart(value: str):
    v = value.strip()
    if v.startswith("'") and v.endswith("'") and len(v) >= 2:
        return v[1:-1]
    try:
        if "." in v or "e" in v.lower():
            return float(v)
        return int(v)
    except Exception:
        return v


def parse_input(payload: str) -> Dict[str, Any]:
    """Parse FDS namelist input (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"input too large (> {MAX_TEXT} bytes)"}
    text = payload.replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(line.split("!")[0] if not line.strip().startswith("!") else ""
                     for line in text.split("\n"))
    records: List[Dict[str, Any]] = []
    warnings: List[str] = []
    for match in re.finditer(r"&([A-Za-z]+)(.*?)/", text, flags=re.S):
        name = match.group(1).upper()
        body = match.group(2)
        records.append({"name": name, "params": _split_params(body),
                        "known": name in KNOWN})
    leftovers = re.sub(r"&[A-Za-z]+.*?/", "", text, flags=re.S).strip()
    if leftovers:
        warnings.append(f"unparsed text: {_text(leftovers, 80)}")
    if not records:
        return {"ok": False, "error": "no namelist records found"}
    by_name: Dict[str, int] = {}
    for record in records:
        by_name[record["name"]] = by_name.get(record["name"], 0) + 1
    mesh = [r["params"] for r in records if r["name"] == "MESH"]
    time_record = next((r["params"] for r in records if r["name"] == "TIME"), {})
    return {"ok": True, "records": records, "count": len(records),
            "by_name": by_name, "meshes": mesh,
            "t_end": time_record.get("T_END"),
            "known_records": sum(1 for r in records if r["known"]),
            "warnings": warnings[:10]}


def info() -> Dict[str, Any]:
    return {
        "number": 313,
        "name": "FDS (Fire Dynamics Simulator)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_input", "info"],
        "native_tools": ["fds_input", "fds_info"],
        "known_records": list(KNOWN),
        "note": "independent namelist parser; no Fortran code copied",
    }


def tool_input(payload: str) -> Dict[str, Any]:
    return parse_input(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "KNOWN", "parse_input", "info",
           "tool_input", "tool_info"]
