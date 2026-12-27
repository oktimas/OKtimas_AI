"""OHIF Viewers integration for OKTIMAS.

DICOM web viewer (web app).
https://github.com/OHIF/Viewers

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OHIF_BASE_URL',)
_OHIF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OHIF_ENDPOINT = _val
        break
_OHIF_AVAILABLE = bool(_OHIF_ENDPOINT)
_OHIF_IMPORT_ERROR = None if _OHIF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OHIF Viewers adapter"
)


_logger = logging.getLogger("oktimas.ohif")


def is_ohif_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OHIF_AVAILABLE


def ohif_memory_add(text: str, namespace: str = "ohif") -> str:
    """Store a note in the OKTIMAS memory layer under the OHIF Viewers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ohif_memory_search(query: str, namespace: str = "ohif", k: int = 3) -> list:
    """Search OKTIMAS memory for OHIF Viewers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ohif_get_info() -> dict:
    """Return OHIF Viewers integration info for discovery/registry."""
    return {
        "name": "OHIF Viewers",
        "repo": "https://github.com/OHIF/Viewers",
        "license": "MIT",
        "kind": "adapter",
        "available": _OHIF_AVAILABLE,
        "load_error": _OHIF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ohif_available",
            "ohif_memory_add",
            "ohif_memory_search",
        ],
    }


__all__ = [
    "is_ohif_available",
    "ohif_memory_add",
    "ohif_memory_search",
    "ohif_get_info",
]

if _OHIF_AVAILABLE:
    _logger.info("OHIF Viewers adapter configured")
else:
    _logger.debug("OHIF Viewers adapter not configured")
