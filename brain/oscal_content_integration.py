"""oscal-content integration for OKTIMAS.

oscal-content (unverified) [1583] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/usnistgov/oscal-content

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OSCAL_CONTENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OSCAL_CONTENT_ENDPOINT = _val
        break
_OSCAL_CONTENT_AVAILABLE = bool(_OSCAL_CONTENT_ENDPOINT)
_OSCAL_CONTENT_IMPORT_ERROR = None if _OSCAL_CONTENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oscal-content adapter"
)


_logger = logging.getLogger("oktimas.oscal_content")


def is_oscal_content_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OSCAL_CONTENT_AVAILABLE


def oscal_content_memory_add(text: str, namespace: str = "oscal_content") -> str:
    """Store a note in the OKTIMAS memory layer under the oscal-content namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oscal_content_memory_search(query: str, namespace: str = "oscal_content", k: int = 3) -> list:
    """Search OKTIMAS memory for oscal-content notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oscal_content_get_info() -> dict:
    """Return oscal-content integration info for discovery/registry."""
    return {
        "name": "oscal-content",
        "repo": "https://github.com/usnistgov/oscal-content",
        "license": "unverified",
        "kind": "adapter",
        "available": _OSCAL_CONTENT_AVAILABLE,
        "load_error": _OSCAL_CONTENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oscal_content_available",
            "oscal_content_memory_add",
            "oscal_content_memory_search",
        ],
    }


__all__ = [
    "is_oscal_content_available",
    "oscal_content_memory_add",
    "oscal_content_memory_search",
    "oscal_content_get_info",
]

if _OSCAL_CONTENT_AVAILABLE:
    _logger.info("oscal-content adapter configured")
else:
    _logger.debug("oscal-content adapter not configured")
