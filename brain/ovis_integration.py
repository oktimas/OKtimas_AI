"""Ovis integration for OKTIMAS.

Ovis (unverified) [93] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ATH-MaaS/Ovis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OVIS_URL',)
_OVIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OVIS_ENDPOINT = _val
        break
_OVIS_AVAILABLE = bool(_OVIS_ENDPOINT)
_OVIS_IMPORT_ERROR = None if _OVIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ovis adapter"
)


_logger = logging.getLogger("oktimas.ovis")


def is_ovis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OVIS_AVAILABLE


def ovis_memory_add(text: str, namespace: str = "ovis") -> str:
    """Store a note in the OKTIMAS memory layer under the Ovis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ovis_memory_search(query: str, namespace: str = "ovis", k: int = 3) -> list:
    """Search OKTIMAS memory for Ovis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ovis_get_info() -> dict:
    """Return Ovis integration info for discovery/registry."""
    return {
        "name": "Ovis",
        "repo": "https://github.com/ATH-MaaS/Ovis",
        "license": "unverified",
        "kind": "adapter",
        "available": _OVIS_AVAILABLE,
        "load_error": _OVIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ovis_available",
            "ovis_memory_add",
            "ovis_memory_search",
        ],
    }


__all__ = [
    "is_ovis_available",
    "ovis_memory_add",
    "ovis_memory_search",
    "ovis_get_info",
]

if _OVIS_AVAILABLE:
    _logger.info("Ovis adapter configured")
else:
    _logger.debug("Ovis adapter not configured")
