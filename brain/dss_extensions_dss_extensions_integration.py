"""dss-extensions/dss-extensions integration for OKTIMAS.

dss-extensions/dss-extensions (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dss-extensions/dss-extensions

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSS_EXTENSIONS_DSS_EXTENSIONS_URL',)
_DSS_EXTENSIONS_DSS_EXTENSIONS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSS_EXTENSIONS_DSS_EXTENSIONS_ENDPOINT = _val
        break
_DSS_EXTENSIONS_DSS_EXTENSIONS_AVAILABLE = bool(_DSS_EXTENSIONS_DSS_EXTENSIONS_ENDPOINT)
_DSS_EXTENSIONS_DSS_EXTENSIONS_IMPORT_ERROR = None if _DSS_EXTENSIONS_DSS_EXTENSIONS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dss-extensions/dss-extensions adapter"
)


_logger = logging.getLogger("oktimas.dss_extensions_dss_extensions")


def is_dss_extensions_dss_extensions_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSS_EXTENSIONS_DSS_EXTENSIONS_AVAILABLE


def dss_extensions_dss_extensions_memory_add(text: str, namespace: str = "dss_extensions_dss_extensions") -> str:
    """Store a note in the OKTIMAS memory layer under the dss-extensions/dss-extensions namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dss_extensions_dss_extensions_memory_search(query: str, namespace: str = "dss_extensions_dss_extensions", k: int = 3) -> list:
    """Search OKTIMAS memory for dss-extensions/dss-extensions notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dss_extensions_dss_extensions_get_info() -> dict:
    """Return dss-extensions/dss-extensions integration info for discovery/registry."""
    return {
        "name": "dss-extensions/dss-extensions",
        "repo": "https://github.com/dss-extensions/dss-extensions",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSS_EXTENSIONS_DSS_EXTENSIONS_AVAILABLE,
        "load_error": _DSS_EXTENSIONS_DSS_EXTENSIONS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dss_extensions_dss_extensions_available",
            "dss_extensions_dss_extensions_memory_add",
            "dss_extensions_dss_extensions_memory_search",
        ],
    }


__all__ = [
    "is_dss_extensions_dss_extensions_available",
    "dss_extensions_dss_extensions_memory_add",
    "dss_extensions_dss_extensions_memory_search",
    "dss_extensions_dss_extensions_get_info",
]

if _DSS_EXTENSIONS_DSS_EXTENSIONS_AVAILABLE:
    _logger.info("dss-extensions/dss-extensions adapter configured")
else:
    _logger.debug("dss-extensions/dss-extensions adapter not configured")
