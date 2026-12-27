"""openlittermap/openlittermap-web integration for OKTIMAS.

openlittermap/openlittermap-web (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openlittermap/openlittermap-web

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENLITTERMAP_OPENLITTERMAP_WEB_URL',)
_OPENLITTERMAP_OPENLITTERMAP_WEB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENLITTERMAP_OPENLITTERMAP_WEB_ENDPOINT = _val
        break
_OPENLITTERMAP_OPENLITTERMAP_WEB_AVAILABLE = bool(_OPENLITTERMAP_OPENLITTERMAP_WEB_ENDPOINT)
_OPENLITTERMAP_OPENLITTERMAP_WEB_IMPORT_ERROR = None if _OPENLITTERMAP_OPENLITTERMAP_WEB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openlittermap/openlittermap-web adapter"
)


_logger = logging.getLogger("oktimas.openlittermap_openlittermap_web")


def is_openlittermap_openlittermap_web_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENLITTERMAP_OPENLITTERMAP_WEB_AVAILABLE


def openlittermap_openlittermap_web_memory_add(text: str, namespace: str = "openlittermap_openlittermap_web") -> str:
    """Store a note in the OKTIMAS memory layer under the openlittermap/openlittermap-web namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openlittermap_openlittermap_web_memory_search(query: str, namespace: str = "openlittermap_openlittermap_web", k: int = 3) -> list:
    """Search OKTIMAS memory for openlittermap/openlittermap-web notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openlittermap_openlittermap_web_get_info() -> dict:
    """Return openlittermap/openlittermap-web integration info for discovery/registry."""
    return {
        "name": "openlittermap/openlittermap-web",
        "repo": "https://github.com/openlittermap/openlittermap-web",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENLITTERMAP_OPENLITTERMAP_WEB_AVAILABLE,
        "load_error": _OPENLITTERMAP_OPENLITTERMAP_WEB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openlittermap_openlittermap_web_available",
            "openlittermap_openlittermap_web_memory_add",
            "openlittermap_openlittermap_web_memory_search",
        ],
    }


__all__ = [
    "is_openlittermap_openlittermap_web_available",
    "openlittermap_openlittermap_web_memory_add",
    "openlittermap_openlittermap_web_memory_search",
    "openlittermap_openlittermap_web_get_info",
]

if _OPENLITTERMAP_OPENLITTERMAP_WEB_AVAILABLE:
    _logger.info("openlittermap/openlittermap-web adapter configured")
else:
    _logger.debug("openlittermap/openlittermap-web adapter not configured")
