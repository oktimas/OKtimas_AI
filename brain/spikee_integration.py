"""spikee integration for OKTIMAS.

spikee (unverified) [478] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ReversecLabs/spikee

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPIKEE_URL',)
_SPIKEE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPIKEE_ENDPOINT = _val
        break
_SPIKEE_AVAILABLE = bool(_SPIKEE_ENDPOINT)
_SPIKEE_IMPORT_ERROR = None if _SPIKEE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spikee adapter"
)


_logger = logging.getLogger("oktimas.spikee")


def is_spikee_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPIKEE_AVAILABLE


def spikee_memory_add(text: str, namespace: str = "spikee") -> str:
    """Store a note in the OKTIMAS memory layer under the spikee namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spikee_memory_search(query: str, namespace: str = "spikee", k: int = 3) -> list:
    """Search OKTIMAS memory for spikee notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spikee_get_info() -> dict:
    """Return spikee integration info for discovery/registry."""
    return {
        "name": "spikee",
        "repo": "https://github.com/ReversecLabs/spikee",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPIKEE_AVAILABLE,
        "load_error": _SPIKEE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spikee_available",
            "spikee_memory_add",
            "spikee_memory_search",
        ],
    }


__all__ = [
    "is_spikee_available",
    "spikee_memory_add",
    "spikee_memory_search",
    "spikee_get_info",
]

if _SPIKEE_AVAILABLE:
    _logger.info("spikee adapter configured")
else:
    _logger.debug("spikee adapter not configured")
