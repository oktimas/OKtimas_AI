"""Cap integration for OKTIMAS.

Cap (unverified) [68] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CapSoftware/Cap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAP_URL',)
_CAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAP_ENDPOINT = _val
        break
_CAP_AVAILABLE = bool(_CAP_ENDPOINT)
_CAP_IMPORT_ERROR = None if _CAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cap adapter"
)


_logger = logging.getLogger("oktimas.cap")


def is_cap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAP_AVAILABLE


def cap_memory_add(text: str, namespace: str = "cap") -> str:
    """Store a note in the OKTIMAS memory layer under the Cap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cap_memory_search(query: str, namespace: str = "cap", k: int = 3) -> list:
    """Search OKTIMAS memory for Cap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cap_get_info() -> dict:
    """Return Cap integration info for discovery/registry."""
    return {
        "name": "Cap",
        "repo": "https://github.com/CapSoftware/Cap",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAP_AVAILABLE,
        "load_error": _CAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cap_available",
            "cap_memory_add",
            "cap_memory_search",
        ],
    }


__all__ = [
    "is_cap_available",
    "cap_memory_add",
    "cap_memory_search",
    "cap_get_info",
]

if _CAP_AVAILABLE:
    _logger.info("Cap adapter configured")
else:
    _logger.debug("Cap adapter not configured")
