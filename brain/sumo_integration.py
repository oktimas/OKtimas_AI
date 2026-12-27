"""SUMO integration for OKTIMAS.

SUMO (unverified) [775] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclipse-sumo/sumo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SUMO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUMO_ENDPOINT = _val
        break
_SUMO_AVAILABLE = bool(_SUMO_ENDPOINT)
_SUMO_IMPORT_ERROR = None if _SUMO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SUMO adapter"
)


_logger = logging.getLogger("oktimas.sumo")


def is_sumo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUMO_AVAILABLE


def sumo_memory_add(text: str, namespace: str = "sumo") -> str:
    """Store a note in the OKTIMAS memory layer under the SUMO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sumo_memory_search(query: str, namespace: str = "sumo", k: int = 3) -> list:
    """Search OKTIMAS memory for SUMO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sumo_get_info() -> dict:
    """Return SUMO integration info for discovery/registry."""
    return {
        "name": "SUMO",
        "repo": "https://github.com/eclipse-sumo/sumo",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUMO_AVAILABLE,
        "load_error": _SUMO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sumo_available",
            "sumo_memory_add",
            "sumo_memory_search",
        ],
    }


__all__ = [
    "is_sumo_available",
    "sumo_memory_add",
    "sumo_memory_search",
    "sumo_get_info",
]

if _SUMO_AVAILABLE:
    _logger.info("SUMO adapter configured")
else:
    _logger.debug("SUMO adapter not configured")
