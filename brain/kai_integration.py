"""Kai integration for OKTIMAS.

Kai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SimonSchubert/Kai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KAI_URL',)
_KAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KAI_ENDPOINT = _val
        break
_KAI_AVAILABLE = bool(_KAI_ENDPOINT)
_KAI_IMPORT_ERROR = None if _KAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kai adapter"
)


_logger = logging.getLogger("oktimas.kai")


def is_kai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KAI_AVAILABLE


def kai_memory_add(text: str, namespace: str = "kai") -> str:
    """Store a note in the OKTIMAS memory layer under the Kai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kai_memory_search(query: str, namespace: str = "kai", k: int = 3) -> list:
    """Search OKTIMAS memory for Kai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kai_get_info() -> dict:
    """Return Kai integration info for discovery/registry."""
    return {
        "name": "Kai",
        "repo": "https://github.com/SimonSchubert/Kai",
        "license": "unverified",
        "kind": "adapter",
        "available": _KAI_AVAILABLE,
        "load_error": _KAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kai_available",
            "kai_memory_add",
            "kai_memory_search",
        ],
    }


__all__ = [
    "is_kai_available",
    "kai_memory_add",
    "kai_memory_search",
    "kai_get_info",
]

if _KAI_AVAILABLE:
    _logger.info("Kai adapter configured")
else:
    _logger.debug("Kai adapter not configured")
