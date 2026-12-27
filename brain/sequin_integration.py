"""Sequin integration for OKTIMAS.

Sequin (unverified) [443] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sequinstream/sequin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEQUIN_URL',)
_SEQUIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEQUIN_ENDPOINT = _val
        break
_SEQUIN_AVAILABLE = bool(_SEQUIN_ENDPOINT)
_SEQUIN_IMPORT_ERROR = None if _SEQUIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sequin adapter"
)


_logger = logging.getLogger("oktimas.sequin")


def is_sequin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEQUIN_AVAILABLE


def sequin_memory_add(text: str, namespace: str = "sequin") -> str:
    """Store a note in the OKTIMAS memory layer under the Sequin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sequin_memory_search(query: str, namespace: str = "sequin", k: int = 3) -> list:
    """Search OKTIMAS memory for Sequin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sequin_get_info() -> dict:
    """Return Sequin integration info for discovery/registry."""
    return {
        "name": "Sequin",
        "repo": "https://github.com/sequinstream/sequin",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEQUIN_AVAILABLE,
        "load_error": _SEQUIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sequin_available",
            "sequin_memory_add",
            "sequin_memory_search",
        ],
    }


__all__ = [
    "is_sequin_available",
    "sequin_memory_add",
    "sequin_memory_search",
    "sequin_get_info",
]

if _SEQUIN_AVAILABLE:
    _logger.info("Sequin adapter configured")
else:
    _logger.debug("Sequin adapter not configured")
