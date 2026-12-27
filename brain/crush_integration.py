"""Crush integration for OKTIMAS.

Crush (unverified) [298] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/charmbracelet/crush

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CRUSH_URL',)
_CRUSH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CRUSH_ENDPOINT = _val
        break
_CRUSH_AVAILABLE = bool(_CRUSH_ENDPOINT)
_CRUSH_IMPORT_ERROR = None if _CRUSH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Crush adapter"
)


_logger = logging.getLogger("oktimas.crush")


def is_crush_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CRUSH_AVAILABLE


def crush_memory_add(text: str, namespace: str = "crush") -> str:
    """Store a note in the OKTIMAS memory layer under the Crush namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def crush_memory_search(query: str, namespace: str = "crush", k: int = 3) -> list:
    """Search OKTIMAS memory for Crush notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def crush_get_info() -> dict:
    """Return Crush integration info for discovery/registry."""
    return {
        "name": "Crush",
        "repo": "https://github.com/charmbracelet/crush",
        "license": "unverified",
        "kind": "adapter",
        "available": _CRUSH_AVAILABLE,
        "load_error": _CRUSH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_crush_available",
            "crush_memory_add",
            "crush_memory_search",
        ],
    }


__all__ = [
    "is_crush_available",
    "crush_memory_add",
    "crush_memory_search",
    "crush_get_info",
]

if _CRUSH_AVAILABLE:
    _logger.info("Crush adapter configured")
else:
    _logger.debug("Crush adapter not configured")
