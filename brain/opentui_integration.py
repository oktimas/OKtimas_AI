"""opentui integration for OKTIMAS.

opentui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anomalyco/opentui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENTUI_URL',)
_OPENTUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENTUI_ENDPOINT = _val
        break
_OPENTUI_AVAILABLE = bool(_OPENTUI_ENDPOINT)
_OPENTUI_IMPORT_ERROR = None if _OPENTUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opentui adapter"
)


_logger = logging.getLogger("oktimas.opentui")


def is_opentui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENTUI_AVAILABLE


def opentui_memory_add(text: str, namespace: str = "opentui") -> str:
    """Store a note in the OKTIMAS memory layer under the opentui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentui_memory_search(query: str, namespace: str = "opentui", k: int = 3) -> list:
    """Search OKTIMAS memory for opentui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opentui_get_info() -> dict:
    """Return opentui integration info for discovery/registry."""
    return {
        "name": "opentui",
        "repo": "https://github.com/anomalyco/opentui",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENTUI_AVAILABLE,
        "load_error": _OPENTUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opentui_available",
            "opentui_memory_add",
            "opentui_memory_search",
        ],
    }


__all__ = [
    "is_opentui_available",
    "opentui_memory_add",
    "opentui_memory_search",
    "opentui_get_info",
]

if _OPENTUI_AVAILABLE:
    _logger.info("opentui adapter configured")
else:
    _logger.debug("opentui adapter not configured")
