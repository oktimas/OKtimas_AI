"""agendav/agendav integration for OKTIMAS.

agendav/agendav (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agendav/agendav

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENDAV_AGENDAV_URL',)
_AGENDAV_AGENDAV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENDAV_AGENDAV_ENDPOINT = _val
        break
_AGENDAV_AGENDAV_AVAILABLE = bool(_AGENDAV_AGENDAV_ENDPOINT)
_AGENDAV_AGENDAV_IMPORT_ERROR = None if _AGENDAV_AGENDAV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agendav/agendav adapter"
)


_logger = logging.getLogger("oktimas.agendav_agendav")


def is_agendav_agendav_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENDAV_AGENDAV_AVAILABLE


def agendav_agendav_memory_add(text: str, namespace: str = "agendav_agendav") -> str:
    """Store a note in the OKTIMAS memory layer under the agendav/agendav namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agendav_agendav_memory_search(query: str, namespace: str = "agendav_agendav", k: int = 3) -> list:
    """Search OKTIMAS memory for agendav/agendav notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agendav_agendav_get_info() -> dict:
    """Return agendav/agendav integration info for discovery/registry."""
    return {
        "name": "agendav/agendav",
        "repo": "https://github.com/agendav/agendav",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENDAV_AGENDAV_AVAILABLE,
        "load_error": _AGENDAV_AGENDAV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agendav_agendav_available",
            "agendav_agendav_memory_add",
            "agendav_agendav_memory_search",
        ],
    }


__all__ = [
    "is_agendav_agendav_available",
    "agendav_agendav_memory_add",
    "agendav_agendav_memory_search",
    "agendav_agendav_get_info",
]

if _AGENDAV_AGENDAV_AVAILABLE:
    _logger.info("agendav/agendav adapter configured")
else:
    _logger.debug("agendav/agendav adapter not configured")
