"""GLPI integration for OKTIMAS.

GLPI (unverified) [793] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/glpi-project/glpi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GLPI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLPI_ENDPOINT = _val
        break
_GLPI_AVAILABLE = bool(_GLPI_ENDPOINT)
_GLPI_IMPORT_ERROR = None if _GLPI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GLPI adapter"
)


_logger = logging.getLogger("oktimas.glpi")


def is_glpi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLPI_AVAILABLE


def glpi_memory_add(text: str, namespace: str = "glpi") -> str:
    """Store a note in the OKTIMAS memory layer under the GLPI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def glpi_memory_search(query: str, namespace: str = "glpi", k: int = 3) -> list:
    """Search OKTIMAS memory for GLPI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def glpi_get_info() -> dict:
    """Return GLPI integration info for discovery/registry."""
    return {
        "name": "GLPI",
        "repo": "https://github.com/glpi-project/glpi",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLPI_AVAILABLE,
        "load_error": _GLPI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_glpi_available",
            "glpi_memory_add",
            "glpi_memory_search",
        ],
    }


__all__ = [
    "is_glpi_available",
    "glpi_memory_add",
    "glpi_memory_search",
    "glpi_get_info",
]

if _GLPI_AVAILABLE:
    _logger.info("GLPI adapter configured")
else:
    _logger.debug("GLPI adapter not configured")
