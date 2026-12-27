"""LightGlue integration for OKTIMAS.

LightGlue (unverified) [162] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cvg/LightGlue

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHTGLUE_URL',)
_LIGHTGLUE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHTGLUE_ENDPOINT = _val
        break
_LIGHTGLUE_AVAILABLE = bool(_LIGHTGLUE_ENDPOINT)
_LIGHTGLUE_IMPORT_ERROR = None if _LIGHTGLUE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LightGlue adapter"
)


_logger = logging.getLogger("oktimas.lightglue")


def is_lightglue_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHTGLUE_AVAILABLE


def lightglue_memory_add(text: str, namespace: str = "lightglue") -> str:
    """Store a note in the OKTIMAS memory layer under the LightGlue namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lightglue_memory_search(query: str, namespace: str = "lightglue", k: int = 3) -> list:
    """Search OKTIMAS memory for LightGlue notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lightglue_get_info() -> dict:
    """Return LightGlue integration info for discovery/registry."""
    return {
        "name": "LightGlue",
        "repo": "https://github.com/cvg/LightGlue",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIGHTGLUE_AVAILABLE,
        "load_error": _LIGHTGLUE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lightglue_available",
            "lightglue_memory_add",
            "lightglue_memory_search",
        ],
    }


__all__ = [
    "is_lightglue_available",
    "lightglue_memory_add",
    "lightglue_memory_search",
    "lightglue_get_info",
]

if _LIGHTGLUE_AVAILABLE:
    _logger.info("LightGlue adapter configured")
else:
    _logger.debug("LightGlue adapter not configured")
