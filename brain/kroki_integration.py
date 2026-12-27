"""Kroki integration for OKTIMAS.

Kroki (MIT) [91] — optional self-hosted Kroki renderer adapter with OKTIMAS memory.
https://github.com/yuzutech/kroki

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room integration:
no upstream source is copied; OKTIMAS-native ops run over the Kroki HTTP API contract.

What OKTIMAS does with it: render diagram sources (Mermaid, PlantUML, Graphviz,
D2, ...) to SVG via a self-hosted Kroki server.

Ops:
    kroki_render(source, output_format) -> {"ok", "svg", ...}
    kroki_memory_add / kroki_memory_search / kroki_get_info / is_kroki_available
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ("KROKI_BASE_URL",)
_KROKI_BASE_URL = ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_KROKI_BASE_URL = _env_endpoint()
_KROKI_AVAILABLE = bool(_KROKI_BASE_URL)
_KROKI_IMPORT_ERROR = None if _KROKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kroki adapter"
)

_LOGGER = logging.getLogger("oktimas.kroki")


def is_kroki_available() -> bool:
    """Return True when the self-hosted Kroki renderer is configured."""
    return _KROKI_AVAILABLE


def kroki_memory_add(text: str, namespace: str = "kroki") -> str:
    """Store one artefact (render output / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kroki_memory_search(query: str, namespace: str = "kroki", k: int = 3) -> list:
    """Recall stored Kroki artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kroki_render(source: str = "", output_format: str = "svg") -> dict:
    """Render a diagram source via the self-hosted Kroki server. Never raises."""
    base = _KROKI_BASE_URL or ""
    if not base:
        return {"ok": False, "slug": "yuzutech/kroki", "error": "KROKI_BASE_URL not set",
                "available": False,
                "message": "set KROKI_BASE_URL to enable the kroki adapter"}
    src = str(source or "").strip()
    if not src:
        return {"ok": False, "slug": "yuzutech/kroki", "error": "empty diagram source"}
    fmt = str(output_format or "svg").strip().lower()
    try:
        import requests
        url = base.rstrip("/") + "/diagram/" + fmt
        r = requests.post(url, json={"diagramSource": src}, timeout=30)
        if r.status_code != 200:
            return {"ok": False, "slug": "yuzutech/kroki",
                    "error": "kroki http_status=%s" % r.status_code, "status": r.status_code}
        svg = r.text or ""
        return {"ok": True, "slug": "yuzutech/kroki", "svg": svg, "bytes": len(svg), "format": fmt}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "slug": "yuzutech/kroki", "error": "%s: %s" % (type(exc).__name__, exc)}


def kroki_get_info() -> dict:
    """Return Kroki integration info for discovery/registry."""
    return {
        "name": "kroki",
        "repo": "https://github.com/yuzutech/kroki",
        "license": "MIT",
        "kind": "adapter",
        "available": _KROKI_AVAILABLE,
        "load_error": _KROKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "base_url": _KROKI_BASE_URL,
        "capabilities": [
            "is_kroki_available",
            "kroki_render",
            "kroki_memory_add",
            "kroki_memory_search",
            "kroki_get_info",
        ],
    }


__all__ = [
    "is_kroki_available",
    "kroki_render",
    "kroki_memory_add",
    "kroki_memory_search",
    "kroki_get_info",
]

if _KROKI_AVAILABLE:
    _LOGGER.info("Kroki adapter configured")
else:
    _LOGGER.debug("Kroki adapter not configured")
