"""pySigma — Sigma rule conversion engine (600-list #491).

Upstream: https://github.com/SigmaHQ/pySigma
License: **LGPL-2.1** (verified via GitHub API 2026-12-10). The library is used
as an installed dependency (LGPL permits use without copying source into this
project); OKTIMAS code below is our own, calling its public API.

Ops (offline, real conversion)
    convert_sigma(yaml_text, target)   Sigma rule -> backend query
    parse_sigma(yaml_text)             collection -> rule ids/titles/levels
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/SigmaHQ/pySigma"
PACKAGE = "pysigma"
PINNED_VERSION = "2.4.0"
LICENSE = "LGPL-2.1"
LICENSE_VERIFIED = "GitHub API license.spdx_id == LGPL-2.1 (2026-12-10); library used, not copied"
MAX_TEXT = 2_000_000
BACKENDS = {"splunk": ("sigma.backends.splunk", "SplunkBackend")}

try:  # optional dependency
    from sigma.collection import SigmaCollection  # type: ignore
    from sigma.backends.splunk import SplunkBackend  # type: ignore

    AVAILABLE = True
    LOAD_ERROR = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("pysigma")
    except Exception:
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover
    SigmaCollection = None  # type: ignore
    SplunkBackend = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = MAX_TEXT) -> str:
    s = "" if value is None else str(value)
    return s[:limit]


def convert_sigma(yaml_text: str, target: str = "splunk") -> Dict[str, Any]:
    """Convert a Sigma rule to a target query language (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"pysigma not installed ({LOAD_ERROR})"}
    if not isinstance(yaml_text, str):
        return {"ok": False, "error": "yaml_text must be a string"}
    if len(yaml_text) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    backend_name = re.sub(r"\W", "", _text(target, 40).lower()) or "splunk"
    if backend_name not in BACKENDS:
        return {"ok": False, "error": f"target must be one of {sorted(BACKENDS)}"}
    try:
        collection = SigmaCollection.from_yaml(yaml_text)
    except Exception as exc:
        return {"ok": False, "error": f"invalid Sigma YAML: {exc}"}
    if not collection.rules:
        return {"ok": False, "error": "no rules found"}
    try:
        backend = SplunkBackend()
        queries = backend.convert(collection)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "target": backend_name, "count": len(queries),
            "queries": [_text(q, 20_000) for q in queries],
            "engine": f"pysigma {INSTALLED_VERSION}"}


def parse_sigma(yaml_text: str) -> Dict[str, Any]:
    """Parse Sigma YAML into a rule summary (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"pysigma not installed ({LOAD_ERROR})"}
    if not isinstance(yaml_text, str):
        return {"ok": False, "error": "yaml_text must be a string"}
    try:
        collection = SigmaCollection.from_yaml(yaml_text)
    except Exception as exc:
        return {"ok": False, "error": f"invalid Sigma YAML: {exc}"}
    rows: List[Dict[str, Any]] = []
    for rule in collection.rules:
        try:
            title = _text(rule.title, 300)
            level = _text(str(rule.level), 40)
            status = _text(str(rule.status), 40)
            rule_id = _text(str(rule.id), 80)
        except Exception:
            title, level, status, rule_id = "", "", "", ""
        rows.append({"title": title, "level": level, "status": status, "id": rule_id})
    return {"ok": True, "count": len(rows), "rules": rows}


def info() -> Dict[str, Any]:
    return {
        "number": 491,
        "name": "pySigma",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["convert_sigma", "parse_sigma", "info"],
        "native_tools": ["sigma_convert", "sigma_collection", "pysigma_info"],
        "backends": sorted(BACKENDS),
        "note": "real Sigma->query conversion via installed LGPL library",
    }


def tool_convert(yaml_text: str, target: str = "splunk") -> Dict[str, Any]:
    return convert_sigma(yaml_text, target)


def tool_parse(yaml_text: str) -> Dict[str, Any]:
    return parse_sigma(yaml_text)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "BACKENDS", "convert_sigma", "parse_sigma",
           "info", "tool_convert", "tool_parse", "tool_info"]
