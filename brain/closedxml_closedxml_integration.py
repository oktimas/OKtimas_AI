"""ClosedXML/ClosedXML integration for OKTIMAS.

ClosedXML/ClosedXML (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ClosedXML/ClosedXML

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLOSEDXML_CLOSEDXML_URL',)
_CLOSEDXML_CLOSEDXML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLOSEDXML_CLOSEDXML_ENDPOINT = _val
        break
_CLOSEDXML_CLOSEDXML_AVAILABLE = bool(_CLOSEDXML_CLOSEDXML_ENDPOINT)
_CLOSEDXML_CLOSEDXML_IMPORT_ERROR = None if _CLOSEDXML_CLOSEDXML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ClosedXML/ClosedXML adapter"
)


_logger = logging.getLogger("oktimas.closedxml_closedxml")


def is_closedxml_closedxml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLOSEDXML_CLOSEDXML_AVAILABLE


def closedxml_closedxml_memory_add(text: str, namespace: str = "closedxml_closedxml") -> str:
    """Store a note in the OKTIMAS memory layer under the ClosedXML/ClosedXML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def closedxml_closedxml_memory_search(query: str, namespace: str = "closedxml_closedxml", k: int = 3) -> list:
    """Search OKTIMAS memory for ClosedXML/ClosedXML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def closedxml_closedxml_get_info() -> dict:
    """Return ClosedXML/ClosedXML integration info for discovery/registry."""
    return {
        "name": "ClosedXML/ClosedXML",
        "repo": "https://github.com/ClosedXML/ClosedXML",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLOSEDXML_CLOSEDXML_AVAILABLE,
        "load_error": _CLOSEDXML_CLOSEDXML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_closedxml_closedxml_available",
            "closedxml_closedxml_memory_add",
            "closedxml_closedxml_memory_search",
        ],
    }


__all__ = [
    "is_closedxml_closedxml_available",
    "closedxml_closedxml_memory_add",
    "closedxml_closedxml_memory_search",
    "closedxml_closedxml_get_info",
]

if _CLOSEDXML_CLOSEDXML_AVAILABLE:
    _logger.info("ClosedXML/ClosedXML adapter configured")
else:
    _logger.debug("ClosedXML/ClosedXML adapter not configured")
