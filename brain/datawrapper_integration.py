"""Datawrapper — chart dataset format (600-list #449).

Upstream: https://github.com/datawrapper/datawrapper
License: **NO LICENSE DECLARED** (GitHub API license: null, 2026-12-21). No code
is copied; this module independently parses the public **Datawrapper chart
dataset JSON** shape (column-oriented: {"columns": {"name": [...]}},
row-oriented: [{"x": 1, "y": 2}], or CSV) into typed rows + column stats.

Ops (offline, deterministic)
    parse_dataset(payload)    columns/rows -> typed rows + per-column stats
    to_csv(payload)           dataset -> CSV text
    info()
"""

from __future__ import annotations

import csv
import io
import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/datawrapper/datawrapper"
LICENSE = "none declared (GitHub license: null)"
LICENSE_VERIFIED = "GitHub API license: null (2026-12-21); independent format parser"
MAX_ROWS = 50_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def _smart(value: Any):
    if isinstance(value, (int, float)) or value is None:
        return value
    text = _text(value, 200)
    if text == "":
        return None
    try:
        if re.match(r"^-?\d+$", text):
            return int(text)
        if re.match(r"^-?\d+\.\d+$", text):
            return float(text)
    except Exception:
        pass
    return text


def _from_columns(columns: Dict[str, Any]) -> Dict[str, Any]:
    names = list(columns.keys())
    lengths = [len(v) for v in columns.values() if isinstance(v, list)]
    rows: List[Dict[str, Any]] = []
    count = min(lengths) if lengths else 0
    for i in range(min(count, MAX_ROWS)):
        rows.append({name: _smart(columns[name][i]) for name in names
                     if isinstance(columns[name], list) and i < len(columns[name])})
    return {"rows": rows, "columns": names,
            "column_length_mismatch": len(set(lengths)) > 1}


def parse_dataset(payload: Any) -> Dict[str, Any]:
    """Parse a Datawrapper-style dataset (JSON columns/rows or CSV) (offline)."""
    if isinstance(payload, str):
        text = payload.strip()
        try:
            data = json.loads(text)
        except Exception:
            return _parse_csv(text)
    else:
        data = payload
    if isinstance(data, dict) and isinstance(data.get("columns"), dict):
        built = _from_columns(data["columns"])
        rows = built["rows"]
        columns = built["columns"]
        mismatch = built["column_length_mismatch"]
    elif isinstance(data, list):
        rows = [row for row in data[:MAX_ROWS] if isinstance(row, dict)]
        columns = sorted({k for row in rows for k in row.keys()})
        mismatch = False
    else:
        return {"ok": False, "error": "dataset must be column JSON, row list or CSV"}
    if not rows or not columns:
        return {"ok": False, "error": "dataset has no rows"}
    stats: Dict[str, Dict[str, Any]] = {}
    for name in columns[:50]:
        values = [row.get(name) for row in rows]
        numbers = [v for v in values if isinstance(v, (int, float))]
        non_null = [v for v in values if v is not None and v != ""]
        stats[name] = {"type": "number" if len(numbers) == len(non_null) and numbers
                       else "text",
                       "count": len(non_null),
                       "min": min(numbers) if numbers else None,
                       "max": max(numbers) if numbers else None}
    return {"ok": True, "rows": len(rows), "columns": columns[:50],
            "stats": stats, "length_mismatch": mismatch,
            "sample": rows[:20]}


def _parse_csv(text: str) -> Dict[str, Any]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return {"ok": False, "error": "empty CSV/JSON"}
    rows = []
    for index, row in enumerate(reader):
        if index >= MAX_ROWS:
            break
        rows.append({str(k): _smart(v) for k, v in row.items() if k is not None})
    if not rows:
        return {"ok": False, "error": "CSV has no rows"}
    columns = sorted({k for row in rows for k in row.keys()})
    return parse_dataset(rows) if not columns else {
        "ok": True, "rows": len(rows), "columns": columns[:50],
        "stats": {}, "length_mismatch": False, "sample": rows[:20]}


def to_csv(payload: Any) -> Dict[str, Any]:
    """Render a dataset to CSV text (offline)."""
    parsed = parse_dataset(payload)
    if not parsed.get("ok"):
        return parsed
    columns = parsed["columns"]
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=columns, extrasaction="ignore",
                            lineterminator="\n")
    writer.writeheader()
    # re-read full rows from the original payload to avoid the 20-row sample cap
    source_rows = []
    if isinstance(payload, str):
        try:
            data = json.loads(payload)
        except Exception:
            data = None
    else:
        data = payload
    if isinstance(data, dict) and isinstance(data.get("columns"), dict):
        built = _from_columns(data["columns"])
        source_rows = built["rows"]
    elif isinstance(data, list):
        source_rows = [row for row in data if isinstance(row, dict)]
    if not source_rows:
        source_rows = parsed["sample"]
    for row in source_rows:
        writer.writerow({k: row.get(k, "") for k in columns})
    return {"ok": True, "csv": out.getvalue(), "rows": len(source_rows)}


def info() -> Dict[str, Any]:
    return {
        "number": 449,
        "name": "Datawrapper (dataset format)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_dataset", "to_csv", "info"],
        "native_tools": ["dw_dataset", "dw_csv", "dw_info"],
        "note": "independent dataset JSON/CSV parser; no code copied",
    }


def tool_dataset(payload: Any) -> Dict[str, Any]:
    return parse_dataset(payload)


def tool_csv(payload: Any) -> Dict[str, Any]:
    return to_csv(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_dataset", "to_csv", "info",
           "tool_dataset", "tool_csv", "tool_info"]
