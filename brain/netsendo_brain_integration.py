"""NetSendo Brain integration for OKTIMAS.

NetSendo Brain (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NetSendo/NetSendo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NETSENDO_BRAIN_URL',)
_NETSENDO_BRAIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETSENDO_BRAIN_ENDPOINT = _val
        break
_NETSENDO_BRAIN_AVAILABLE = bool(_NETSENDO_BRAIN_ENDPOINT)
_NETSENDO_BRAIN_IMPORT_ERROR = None if _NETSENDO_BRAIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NetSendo Brain adapter"
)


_logger = logging.getLogger("oktimas.netsendo_brain")


def is_netsendo_brain_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETSENDO_BRAIN_AVAILABLE


def netsendo_brain_memory_add(text: str, namespace: str = "netsendo_brain") -> str:
    """Store a note in the OKTIMAS memory layer under the NetSendo Brain namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netsendo_brain_memory_search(query: str, namespace: str = "netsendo_brain", k: int = 3) -> list:
    """Search OKTIMAS memory for NetSendo Brain notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netsendo_brain_get_info() -> dict:
    """Return NetSendo Brain integration info for discovery/registry."""
    return {
        "name": "NetSendo Brain",
        "repo": "https://github.com/NetSendo/NetSendo",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETSENDO_BRAIN_AVAILABLE,
        "load_error": _NETSENDO_BRAIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_netsendo_brain_available",
            "netsendo_brain_memory_add",
            "netsendo_brain_memory_search",
        ],
    }


__all__ = [
    "is_netsendo_brain_available",
    "netsendo_brain_memory_add",
    "netsendo_brain_memory_search",
    "netsendo_brain_get_info",
]

if _NETSENDO_BRAIN_AVAILABLE:
    _logger.info("NetSendo Brain adapter configured")
else:
    _logger.debug("NetSendo Brain adapter not configured")
