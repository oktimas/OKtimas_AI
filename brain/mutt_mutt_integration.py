"""mutt/mutt integration for OKTIMAS.

mutt/mutt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mutt/mutt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MUTT_MUTT_URL',)
_MUTT_MUTT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MUTT_MUTT_ENDPOINT = _val
        break
_MUTT_MUTT_AVAILABLE = bool(_MUTT_MUTT_ENDPOINT)
_MUTT_MUTT_IMPORT_ERROR = None if _MUTT_MUTT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mutt/mutt adapter"
)


_logger = logging.getLogger("oktimas.mutt_mutt")


def is_mutt_mutt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MUTT_MUTT_AVAILABLE


def mutt_mutt_memory_add(text: str, namespace: str = "mutt_mutt") -> str:
    """Store a note in the OKTIMAS memory layer under the mutt/mutt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mutt_mutt_memory_search(query: str, namespace: str = "mutt_mutt", k: int = 3) -> list:
    """Search OKTIMAS memory for mutt/mutt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mutt_mutt_get_info() -> dict:
    """Return mutt/mutt integration info for discovery/registry."""
    return {
        "name": "mutt/mutt",
        "repo": "https://github.com/mutt/mutt",
        "license": "unverified",
        "kind": "adapter",
        "available": _MUTT_MUTT_AVAILABLE,
        "load_error": _MUTT_MUTT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mutt_mutt_available",
            "mutt_mutt_memory_add",
            "mutt_mutt_memory_search",
        ],
    }


__all__ = [
    "is_mutt_mutt_available",
    "mutt_mutt_memory_add",
    "mutt_mutt_memory_search",
    "mutt_mutt_get_info",
]

if _MUTT_MUTT_AVAILABLE:
    _logger.info("mutt/mutt adapter configured")
else:
    _logger.debug("mutt/mutt adapter not configured")
