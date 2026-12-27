"""sdmx1 — SDMX statistical data, native OKTIMAS integration (repo #19).

Upstream: https://github.com/khaeru/sdmx (Apache-2.0, verified via GitHub API
2026-12-06). Source is NOT vendored; installed PyPI package ``sdmx1==2.28.0``
is wrapped in offline-first OKTIMAS ops.

Ops
    build_query_url(agency, flow, key, ...)   canonical SDMX REST URL (offline)
    parse_url(url)                            split an SDMX REST URL (offline)
    to_records(data)                          dataset/pandas -> records (offline)
    fetch(agency, flow, key, ...)             live SDMX endpoint (opt-in)
    info()

Safety
    * Network opt-in per call (``allow_network=True``).
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qsl, urlencode, urlsplit

REPO = "https://github.com/khaeru/sdmx"
PACKAGE = "sdmx1"
PINNED_VERSION = "2.28.0"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-06)"
BASE_REST = "https://sdmx.org/api/v1"
MAX_ROWS = 2000

try:  # optional dependency
    import sdmx  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("sdmx1")
    except Exception:
        INSTALLED_VERSION = getattr(sdmx, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    sdmx = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""

_SEGMENT = re.compile(r"^[A-Za-z0-9_.\-]{1,80}$")


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def build_query_url(agency: str, dataflow: str, key: str = "", version: str = "latest",
                    base: str = BASE_REST, **params: Any) -> Dict[str, Any]:
    """Build a canonical SDMX REST data URL (offline, deterministic)."""
    parts = {"agency": _text(agency, 80), "dataflow": _text(dataflow, 80),
             "version": _text(version, 20) or "latest"}
    for name, value in parts.items():
        if not _SEGMENT.match(value):
            return {"ok": False, "error": f"invalid {name}: {value!r}"}
    base_clean = _text(base, 300).rstrip("/")
    if not base_clean.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be an http(s) URL"}
    key_clean = _text(key, 200) or "all"
    if not re.match(r"^[A-Za-z0-9_.\-+ ]*$", key_clean):
        return {"ok": False, "error": "key contains invalid characters"}
    url = f"{base_clean}/data/{parts['agency']},{parts['dataflow']},{parts['version']}/{key_clean}"
    query = {k: _text(v, 200) for k, v in params.items() if v not in (None, "")}
    if query:
        url += "?" + urlencode(query)
    return {"ok": True, "url": url, **parts, "key": key_clean, "params": query}


def parse_url(url: str) -> Dict[str, Any]:
    """Split an SDMX REST data URL into agency/dataflow/version/key/params."""
    text = _text(url, 1000)
    if not text.startswith(("http://", "https://")):
        return {"ok": False, "error": "url must be http(s)"}
    split = urlsplit(text)
    match = re.search(r"/data/([^/]+)/([^/?#]+)", split.path)
    if not match:
        return {"ok": False, "error": "no /data/<flowRef>/<key> segment"}
    ref, key = match.group(1), match.group(2)
    pieces = ref.split(",")
    if len(pieces) < 2:
        return {"ok": False, "error": "flowRef must be agency,dataflow[,version]"}
    out = {
        "ok": True, "host": split.netloc, "agency": pieces[0], "dataflow": pieces[1],
        "version": pieces[2] if len(pieces) > 2 else "latest",
        "key": key, "params": dict(parse_qsl(split.query)),
    }
    return out


def to_records(data: Any, limit: int = 500) -> Dict[str, Any]:
    """Convert an sdmx dataset / pandas object into tidy records (offline)."""
    if data is None:
        return {"ok": False, "error": "data is required"}
    # Plain dict / list inputs are already tidy — never send them through sdmx.
    if isinstance(data, dict):
        rows = [{"key": _text(k, 200), "value": _num(v)} for k, v in list(data.items())[:MAX_ROWS]]
        return {"ok": True, "count": len(rows), "records": rows}
    if isinstance(data, (list, tuple)):
        rows = [r for r in data if isinstance(r, dict)][:MAX_ROWS]
        return {"ok": True, "count": len(rows), "records": rows}
    obj = data
    try:
        if AVAILABLE and hasattr(sdmx, "to_pandas") and not hasattr(data, "reset_index"):
            obj = sdmx.to_pandas(data)
        if hasattr(obj, "reset_index"):
            frame = obj.reset_index()
            rows = frame.to_dict(orient="records")
            records = []
            for row in rows[: max(1, min(int(limit or 500), MAX_ROWS))]:
                records.append({_text(k, 80): (_num(v)) for k, v in row.items()})
            return {"ok": True, "count": len(records), "records": records}
        if isinstance(obj, dict):
            rows = [{"key": _text(k, 200), "value": _num(v)} for k, v in list(obj.items())[:MAX_ROWS]]
            return {"ok": True, "count": len(rows), "records": rows}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": False, "error": f"unsupported data type: {type(data).__name__}"}


def _num(value: Any) -> Any:
    try:
        return float(value)
    except Exception:
        return value


def fetch(agency: str, dataflow: str, key: str = "", version: str = "latest",
          *, allow_network: bool = False, **params: Any) -> Dict[str, Any]:
    """Fetch an SDMX dataset from a live endpoint (network opt-in)."""
    url_result = build_query_url(agency, dataflow, key, version, **params)
    if not url_result["ok"]:
        return url_result
    if not allow_network:
        return {"ok": False, "url": url_result["url"],
                "error": "network disabled: pass allow_network=True (user-approved) to query SDMX"}
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"sdmx1 not installed ({LOAD_ERROR})"}
    try:
        client = sdmx.Client(agency)
        data = client.get(resource_type="data", resource_id=dataflow,
                          key=key or "all", params={"version": version, **params})
        return {"ok": True, "url": url_result["url"], **to_records(data)}
    except Exception as exc:
        return {"ok": False, "url": url_result["url"], "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 19,
        "name": "sdmx1",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True",
        "ops": ["build_query_url", "parse_url", "to_records", "fetch", "info"],
        "native_tools": ["sdmx_url", "sdmx_parse_url", "sdmx_fetch", "sdmx_info"],
    }


def tool_url(agency: str, dataflow: str, key: str = "", version: str = "latest",
             base: str = BASE_REST, **params: Any) -> Dict[str, Any]:
    return build_query_url(agency, dataflow, key, version, base, **params)


def tool_parse_url(url: str) -> Dict[str, Any]:
    return parse_url(url)


def tool_fetch(agency: str, dataflow: str, key: str = "", version: str = "latest",
               allow_network: bool = False) -> Dict[str, Any]:
    return fetch(agency, dataflow, key, version, allow_network=allow_network)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "build_query_url", "parse_url", "to_records",
           "fetch", "info", "tool_url", "tool_parse_url", "tool_fetch", "tool_info"]
