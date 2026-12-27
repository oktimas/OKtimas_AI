"""neomutt/neomutt integration for OKTIMAS.

neomutt/neomutt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neomutt/neomutt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEOMUTT_NEOMUTT_URL',)
_NEOMUTT_NEOMUTT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEOMUTT_NEOMUTT_ENDPOINT = _val
        break
_NEOMUTT_NEOMUTT_AVAILABLE = bool(_NEOMUTT_NEOMUTT_ENDPOINT)
_NEOMUTT_NEOMUTT_IMPORT_ERROR = None if _NEOMUTT_NEOMUTT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the neomutt/neomutt adapter"
)


_logger = logging.getLogger("oktimas.neomutt_neomutt")


def is_neomutt_neomutt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEOMUTT_NEOMUTT_AVAILABLE


def neomutt_neomutt_memory_add(text: str, namespace: str = "neomutt_neomutt") -> str:
    """Store a note in the OKTIMAS memory layer under the neomutt/neomutt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neomutt_neomutt_memory_search(query: str, namespace: str = "neomutt_neomutt", k: int = 3) -> list:
    """Search OKTIMAS memory for neomutt/neomutt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neomutt_neomutt_get_info() -> dict:
    """Return neomutt/neomutt integration info for discovery/registry."""
    return {
        "name": "neomutt/neomutt",
        "repo": "https://github.com/neomutt/neomutt",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEOMUTT_NEOMUTT_AVAILABLE,
        "load_error": _NEOMUTT_NEOMUTT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neomutt_neomutt_available",
            "neomutt_neomutt_memory_add",
            "neomutt_neomutt_memory_search",
        ],
    }


__all__ = [
    "is_neomutt_neomutt_available",
    "neomutt_neomutt_memory_add",
    "neomutt_neomutt_memory_search",
    "neomutt_neomutt_get_info",
]

if _NEOMUTT_NEOMUTT_AVAILABLE:
    _logger.info("neomutt/neomutt adapter configured")
else:
    _logger.debug("neomutt/neomutt adapter not configured")
