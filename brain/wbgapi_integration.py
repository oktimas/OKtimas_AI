"""wbgapi — World Bank data, native OKTIMAS integration (repo #18).

Upstream: https://github.com/tgherzog/wbgapi (MIT, verified via GitHub API
2026-12-06). Source is NOT vendored; installed PyPI package ``wbgapi==1.0.14``
is wrapped in offline-first OKTIMAS ops.

Ops
    validate_indicator(code)            indicator-code sanity (offline)
    parse_dataframe(df)                 World Bank DataFrame -> records (offline)
    format_table(records, fmt)          markdown / csv / json text (offline)
    fetch(indicator, economies, time)   live World Bank API (opt-in)
    search(query)                       live indicator search (opt-in)
    info()

Safety
    * Network opt-in per call (``allow_network=True``).
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Optional

REPO = "https://github.com/tgherzog/wbgapi"
PACKAGE = "wbgapi"
PINNED_VERSION = "1.0.14"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-06)"
MAX_SERIES = 40

try:  # optional dependency
    import wbgapi as wb  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("wbgapi")
    except Exception:
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover
    wb = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""

INDICATOR_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._]{1,60}$")


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def validate_indicator(code: Any) -> Dict[str, Any]:
    """Validate a World Bank indicator code shape (offline, no network)."""
    text = _text(code, 80)
    if not text:
        return {"ok": False, "error": "indicator code is required"}
    if not INDICATOR_RE.match(text):
        return {"ok": False, "error": "indicator code looks invalid", "code": text}
    return {"ok": True, "code": text.upper()}


def parse_dataframe(df: Any, limit: int = 500) -> Dict[str, Any]:
    """Convert a World Bank wide DataFrame into tidy records (offline)."""
    if df is None:
        return {"ok": False, "error": "dataframe is required"}
    try:
        frame = df.reset_index() if hasattr(df, "reset_index") else None
        if frame is None:
            return {"ok": False, "error": "expected a pandas DataFrame-like object"}
        index_col = str(frame.columns[0])
        rows = frame.to_dict(orient="records")
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    records: List[Dict[str, Any]] = []
    for row in rows[: max(1, min(int(limit or 500), 5000))]:
        entity = _text(row.pop(index_col, ""), 120)
        for year, value in row.items():
            if value is None:
                continue
            try:
                numeric = float(value)
            except Exception:
                continue
            records.append({"economy": entity, "year": _text(year, 12), "value": numeric})
    return {"ok": True, "count": len(records), "records": records, "index": index_col}


def format_table(records: Iterable[Any], fmt: str = "markdown", limit: int = 200) -> Dict[str, Any]:
    """Render tidy records as markdown / csv / json text (offline)."""
    rows = [r for r in (records or []) if isinstance(r, dict)][: max(1, min(int(limit or 200), 2000))]
    style = (fmt or "markdown").strip().lower()
    if style == "json":
        import json

        return {"ok": True, "format": "json", "text": json.dumps(rows, ensure_ascii=False)}
    if style == "csv":
        lines = ["economy,year,value"]
        for r in rows:
            lines.append(f"{_text(r.get('economy'),120)},{_text(r.get('year'),12)},{r.get('value')}")
        return {"ok": True, "format": "csv", "text": "\n".join(lines)}
    lines = ["| Economy | Year | Value |", "|---|---|---|"]
    for r in rows:
        lines.append(f"| {_text(r.get('economy'),120)} | {_text(r.get('year'),12)} | {r.get('value')} |")
    return {"ok": True, "format": "markdown", "text": "\n".join(lines)}


def fetch(indicator: str, economies: Any = "all", time: Any = "2015:2024",
          *, allow_network: bool = False) -> Dict[str, Any]:
    """Fetch World Bank series (network opt-in)."""
    check = validate_indicator(indicator)
    if not check["ok"]:
        return check
    if not allow_network:
        return {"ok": False, "indicator": check["code"],
                "error": "network disabled: pass allow_network=True (user-approved) to call the World Bank API"}
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"wbgapi not installed ({LOAD_ERROR})"}
    try:
        frame = wb.data.DataFrame(check["code"], economies, time=time)
        return {"ok": True, "indicator": check["code"], **parse_dataframe(frame)}
    except Exception as exc:
        return {"ok": False, "indicator": check["code"], "error": f"{type(exc).__name__}: {exc}"}


def search(query: str, *, allow_network: bool = False) -> Dict[str, Any]:
    """Search World Bank indicators (network opt-in)."""
    text = _text(query, 300)
    if len(text) < 2:
        return {"ok": False, "error": "query must be at least 2 characters"}
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved)"}
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"wbgapi not installed ({LOAD_ERROR})"}
    try:
        result = wb.series.info(q=text)
        rows = []
        items = getattr(result, "items", None)
        for item in (items if items is not None else result or []):
            if isinstance(item, dict):
                rows.append({"id": _text(item.get("id"), 80), "name": _text(item.get("value"), 300)})
        return {"ok": True, "query": text, "count": len(rows[:MAX_SERIES]), "indicators": rows[:MAX_SERIES]}
    except Exception as exc:
        return {"ok": False, "query": text, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 18,
        "name": "wbgapi",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True",
        "ops": ["validate_indicator", "parse_dataframe", "format_table", "fetch", "search", "info"],
        "native_tools": ["wb_indicator", "wb_table", "wb_fetch", "wb_info"],
    }


def tool_indicator(code: Any) -> Dict[str, Any]:
    return validate_indicator(code)


def tool_table(records: Any, fmt: str = "markdown") -> Dict[str, Any]:
    return format_table(records, fmt)


def tool_fetch(indicator: str, economies: Any = "all", time: Any = "2015:2024",
               allow_network: bool = False) -> Dict[str, Any]:
    return fetch(indicator, economies, time, allow_network=allow_network)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "validate_indicator", "parse_dataframe",
           "format_table", "fetch", "search", "info", "tool_indicator",
           "tool_table", "tool_fetch", "tool_info"]
