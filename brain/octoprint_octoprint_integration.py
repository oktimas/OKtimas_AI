"""OctoPrint/OctoPrint integration for OKTIMAS.

OctoPrint/OctoPrint (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OctoPrint/OctoPrint

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OCTOPRINT_OCTOPRINT_URL',)
_OCTOPRINT_OCTOPRINT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OCTOPRINT_OCTOPRINT_ENDPOINT = _val
        break
_OCTOPRINT_OCTOPRINT_AVAILABLE = bool(_OCTOPRINT_OCTOPRINT_ENDPOINT)
_OCTOPRINT_OCTOPRINT_IMPORT_ERROR = None if _OCTOPRINT_OCTOPRINT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OctoPrint/OctoPrint adapter"
)


_logger = logging.getLogger("oktimas.octoprint_octoprint")


def is_octoprint_octoprint_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OCTOPRINT_OCTOPRINT_AVAILABLE


def octoprint_octoprint_memory_add(text: str, namespace: str = "octoprint_octoprint") -> str:
    """Store a note in the OKTIMAS memory layer under the OctoPrint/OctoPrint namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def octoprint_octoprint_memory_search(query: str, namespace: str = "octoprint_octoprint", k: int = 3) -> list:
    """Search OKTIMAS memory for OctoPrint/OctoPrint notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def octoprint_octoprint_get_info() -> dict:
    """Return OctoPrint/OctoPrint integration info for discovery/registry."""
    return {
        "name": "OctoPrint/OctoPrint",
        "repo": "https://github.com/OctoPrint/OctoPrint",
        "license": "unverified",
        "kind": "adapter",
        "available": _OCTOPRINT_OCTOPRINT_AVAILABLE,
        "load_error": _OCTOPRINT_OCTOPRINT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_octoprint_octoprint_available",
            "octoprint_octoprint_memory_add",
            "octoprint_octoprint_memory_search",
        ],
    }


__all__ = [
    "is_octoprint_octoprint_available",
    "octoprint_octoprint_memory_add",
    "octoprint_octoprint_memory_search",
    "octoprint_octoprint_get_info",
]

if _OCTOPRINT_OCTOPRINT_AVAILABLE:
    _logger.info("OctoPrint/OctoPrint adapter configured")
else:
    _logger.debug("OctoPrint/OctoPrint adapter not configured")
