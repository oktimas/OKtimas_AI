"""gmetais/YellowLabTools integration for OKTIMAS.

gmetais/YellowLabTools (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gmetais/YellowLabTools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GMETAIS_YELLOWLABTOOLS_URL',)
_GMETAIS_YELLOWLABTOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GMETAIS_YELLOWLABTOOLS_ENDPOINT = _val
        break
_GMETAIS_YELLOWLABTOOLS_AVAILABLE = bool(_GMETAIS_YELLOWLABTOOLS_ENDPOINT)
_GMETAIS_YELLOWLABTOOLS_IMPORT_ERROR = None if _GMETAIS_YELLOWLABTOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gmetais/YellowLabTools adapter"
)


_logger = logging.getLogger("oktimas.gmetais_yellowlabtools")


def is_gmetais_yellowlabtools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GMETAIS_YELLOWLABTOOLS_AVAILABLE


def gmetais_yellowlabtools_memory_add(text: str, namespace: str = "gmetais_yellowlabtools") -> str:
    """Store a note in the OKTIMAS memory layer under the gmetais/YellowLabTools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gmetais_yellowlabtools_memory_search(query: str, namespace: str = "gmetais_yellowlabtools", k: int = 3) -> list:
    """Search OKTIMAS memory for gmetais/YellowLabTools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gmetais_yellowlabtools_get_info() -> dict:
    """Return gmetais/YellowLabTools integration info for discovery/registry."""
    return {
        "name": "gmetais/YellowLabTools",
        "repo": "https://github.com/gmetais/YellowLabTools",
        "license": "unverified",
        "kind": "adapter",
        "available": _GMETAIS_YELLOWLABTOOLS_AVAILABLE,
        "load_error": _GMETAIS_YELLOWLABTOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gmetais_yellowlabtools_available",
            "gmetais_yellowlabtools_memory_add",
            "gmetais_yellowlabtools_memory_search",
        ],
    }


__all__ = [
    "is_gmetais_yellowlabtools_available",
    "gmetais_yellowlabtools_memory_add",
    "gmetais_yellowlabtools_memory_search",
    "gmetais_yellowlabtools_get_info",
]

if _GMETAIS_YELLOWLABTOOLS_AVAILABLE:
    _logger.info("gmetais/YellowLabTools adapter configured")
else:
    _logger.debug("gmetais/YellowLabTools adapter not configured")
