"""nod integration for OKTIMAS.

nod (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/n8n-io/nod

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOD_URL',)
_NOD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOD_ENDPOINT = _val
        break
_NOD_AVAILABLE = bool(_NOD_ENDPOINT)
_NOD_IMPORT_ERROR = None if _NOD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nod adapter"
)


_logger = logging.getLogger("oktimas.nod")


def is_nod_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOD_AVAILABLE


def nod_memory_add(text: str, namespace: str = "nod") -> str:
    """Store a note in the OKTIMAS memory layer under the nod namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nod_memory_search(query: str, namespace: str = "nod", k: int = 3) -> list:
    """Search OKTIMAS memory for nod notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nod_get_info() -> dict:
    """Return nod integration info for discovery/registry."""
    return {
        "name": "nod",
        "repo": "https://github.com/n8n-io/nod",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOD_AVAILABLE,
        "load_error": _NOD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nod_available",
            "nod_memory_add",
            "nod_memory_search",
        ],
    }


__all__ = [
    "is_nod_available",
    "nod_memory_add",
    "nod_memory_search",
    "nod_get_info",
]

if _NOD_AVAILABLE:
    _logger.info("nod adapter configured")
else:
    _logger.debug("nod adapter not configured")
