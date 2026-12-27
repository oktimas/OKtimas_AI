"""Volatility3 — memory-forensics JSON output parser (600-list #484).

Upstream: https://github.com/volatilityfoundation/volatility3
License: **NOASSERTION on GitHub API** (Volatility Software License) — verified
2026-12-10. No framework code is copied; this module independently parses
Volatility3's public **JSON renderer output** (columns/rows or nested trees).

Ops (offline, deterministic)
    parse_json(payload)        plugin JSON -> rows of records
    process_summary(payload)   pslist-style rows -> process table summary
    info()
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/volatilityfoundation/volatility3"
LICENSE = "NOASSERTION (Volatility Software License)"
LICENSE_VERIFIED = "GitHub API NOASSERTION 2026-12-10; independent JSON parser"
MAX_TEXT = 50_000_000
MAX_ROWS = 50_000


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _norm_row(row: Dict[str, Any]) -> Dict[str, Any]:
    lowered = {str(k).lower(): v for k, v in row.items()}
    def pick(*names: str) -> Any:
        for name in names:
            if name in lowered:
                return lowered[name]
        return None
    return {"pid": pick("pid", "process id"),
            "ppid": pick("ppid", "parent pid"),
            "name": _text(pick("imagefilename", "image name", "name", "process"), 300),
            "offset": _text(pick("offset", "offset(v)"), 40),
            "extra": {k: _text(v, 120) for k, v in lowered.items()
                      if k not in ("pid", "ppid", "imagefilename", "image name",
                                   "name", "process", "offset", "offset(v)")}}


def _walk(node: Any, out: List[Dict[str, Any]]) -> None:
    if isinstance(node, list):
        for item in node[:MAX_ROWS]:
            _walk(item, out)
        return
    if not isinstance(node, dict):
        return
    children = node.get("__children")
    if isinstance(children, list):
        for child in children[:MAX_ROWS]:
            _walk(child, out)
        return
    if "rows" in node and isinstance(node["rows"], list):
        for row in node["rows"][:MAX_ROWS]:
            if isinstance(row, dict):
                out.append(row)
        return
    out.append(node)


def parse_json(payload: Any) -> Dict[str, Any]:
    """Parse Volatility3 JSON renderer output into flat rows (offline)."""
    if isinstance(payload, str):
        if len(payload) > MAX_TEXT:
            return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    rows: List[Dict[str, Any]] = []
    try:
        _walk(data, rows)
    except RecursionError:
        return {"ok": False, "error": "JSON nesting too deep"}
    records = [_norm_row(row) for row in rows if isinstance(row, dict)]
    records = [r for r in records if r["name"] or r["pid"] is not None]
    return {"ok": True, "count": len(records), "rows": records[:5000]}


def process_summary(payload: Any) -> Dict[str, Any]:
    """Summarise a pslist-style JSON (offline)."""
    parsed = payload if isinstance(payload, dict) and payload.get("ok") else parse_json(payload)
    if not parsed.get("ok"):
        return parsed
    rows = parsed["rows"]
    names: Dict[str, int] = {}
    roots = 0
    for row in rows:
        name = row.get("name") or "(unknown)"
        names[name] = names.get(name, 0) + 1
        try:
            if int(row.get("ppid") or 0) == 0:
                roots += 1
        except Exception:
            continue
    top = [{"name": k, "count": v}
           for k, v in sorted(names.items(), key=lambda kv: (-kv[1], kv[0]))[:30]]
    return {"ok": True, "processes": len(rows), "unique_names": len(names),
            "roots": roots, "top_names": top}


def info() -> Dict[str, Any]:
    return {
        "number": 484,
        "name": "Volatility3 (JSON output)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_json", "process_summary", "info"],
        "native_tools": ["vol_json", "vol_processes", "vol_info"],
        "limits": {"max_rows": MAX_ROWS},
        "note": "independent JSON-output parser; no Volatility code copied",
    }


def tool_parse(payload: Any) -> Dict[str, Any]:
    return parse_json(payload)


def tool_processes(payload: Any) -> Dict[str, Any]:
    return process_summary(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_json", "process_summary", "info",
           "tool_parse", "tool_processes", "tool_info"]
