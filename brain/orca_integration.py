"""orca integration for OKTIMAS.

orca (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stablyai/orca

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORCA_URL',)
_ORCA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORCA_ENDPOINT = _val
        break
_ORCA_AVAILABLE = bool(_ORCA_ENDPOINT)
_ORCA_IMPORT_ERROR = None if _ORCA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the orca adapter"
)


_logger = logging.getLogger("oktimas.orca")


def is_orca_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORCA_AVAILABLE


def orca_memory_add(text: str, namespace: str = "orca") -> str:
    """Store a note in the OKTIMAS memory layer under the orca namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orca_memory_search(query: str, namespace: str = "orca", k: int = 3) -> list:
    """Search OKTIMAS memory for orca notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orca_get_info() -> dict:
    """Return orca integration info for discovery/registry."""
    return {
        "name": "orca",
        "repo": "https://github.com/stablyai/orca",
        "license": "unverified",
        "kind": "adapter",
        "available": _ORCA_AVAILABLE,
        "load_error": _ORCA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orca_available",
            "orca_memory_add",
            "orca_memory_search",
        ],
    }


__all__ = [
    "is_orca_available",
    "orca_memory_add",
    "orca_memory_search",
    "orca_get_info",
]

if _ORCA_AVAILABLE:
    _logger.info("orca adapter configured")
else:
    _logger.debug("orca adapter not configured")
