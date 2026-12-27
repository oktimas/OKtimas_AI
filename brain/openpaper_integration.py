"""openpaper integration for OKTIMAS.

openpaper (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/khoj-ai/openpaper

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENPAPER_URL',)
_OPENPAPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPAPER_ENDPOINT = _val
        break
_OPENPAPER_AVAILABLE = bool(_OPENPAPER_ENDPOINT)
_OPENPAPER_IMPORT_ERROR = None if _OPENPAPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openpaper adapter"
)


_logger = logging.getLogger("oktimas.openpaper")


def is_openpaper_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPAPER_AVAILABLE


def openpaper_memory_add(text: str, namespace: str = "openpaper") -> str:
    """Store a note in the OKTIMAS memory layer under the openpaper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openpaper_memory_search(query: str, namespace: str = "openpaper", k: int = 3) -> list:
    """Search OKTIMAS memory for openpaper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openpaper_get_info() -> dict:
    """Return openpaper integration info for discovery/registry."""
    return {
        "name": "openpaper",
        "repo": "https://github.com/khoj-ai/openpaper",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENPAPER_AVAILABLE,
        "load_error": _OPENPAPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openpaper_available",
            "openpaper_memory_add",
            "openpaper_memory_search",
        ],
    }


__all__ = [
    "is_openpaper_available",
    "openpaper_memory_add",
    "openpaper_memory_search",
    "openpaper_get_info",
]

if _OPENPAPER_AVAILABLE:
    _logger.info("openpaper adapter configured")
else:
    _logger.debug("openpaper adapter not configured")
