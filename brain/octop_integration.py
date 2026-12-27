"""Octop integration for OKTIMAS.

Octop (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TencentCloud/Octop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OCTOP_URL',)
_OCTOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OCTOP_ENDPOINT = _val
        break
_OCTOP_AVAILABLE = bool(_OCTOP_ENDPOINT)
_OCTOP_IMPORT_ERROR = None if _OCTOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Octop adapter"
)


_logger = logging.getLogger("oktimas.octop")


def is_octop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OCTOP_AVAILABLE


def octop_memory_add(text: str, namespace: str = "octop") -> str:
    """Store a note in the OKTIMAS memory layer under the Octop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def octop_memory_search(query: str, namespace: str = "octop", k: int = 3) -> list:
    """Search OKTIMAS memory for Octop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def octop_get_info() -> dict:
    """Return Octop integration info for discovery/registry."""
    return {
        "name": "Octop",
        "repo": "https://github.com/TencentCloud/Octop",
        "license": "unverified",
        "kind": "adapter",
        "available": _OCTOP_AVAILABLE,
        "load_error": _OCTOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_octop_available",
            "octop_memory_add",
            "octop_memory_search",
        ],
    }


__all__ = [
    "is_octop_available",
    "octop_memory_add",
    "octop_memory_search",
    "octop_get_info",
]

if _OCTOP_AVAILABLE:
    _logger.info("Octop adapter configured")
else:
    _logger.debug("Octop adapter not configured")
