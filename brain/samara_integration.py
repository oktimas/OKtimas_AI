"""SAMARA integration for OKTIMAS.

SAMARA (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/panksmish/samara

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAMARA_URL',)
_SAMARA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAMARA_ENDPOINT = _val
        break
_SAMARA_AVAILABLE = bool(_SAMARA_ENDPOINT)
_SAMARA_IMPORT_ERROR = None if _SAMARA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SAMARA adapter"
)


_logger = logging.getLogger("oktimas.samara")


def is_samara_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAMARA_AVAILABLE


def samara_memory_add(text: str, namespace: str = "samara") -> str:
    """Store a note in the OKTIMAS memory layer under the SAMARA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def samara_memory_search(query: str, namespace: str = "samara", k: int = 3) -> list:
    """Search OKTIMAS memory for SAMARA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def samara_get_info() -> dict:
    """Return SAMARA integration info for discovery/registry."""
    return {
        "name": "SAMARA",
        "repo": "https://github.com/panksmish/samara",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAMARA_AVAILABLE,
        "load_error": _SAMARA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_samara_available",
            "samara_memory_add",
            "samara_memory_search",
        ],
    }


__all__ = [
    "is_samara_available",
    "samara_memory_add",
    "samara_memory_search",
    "samara_get_info",
]

if _SAMARA_AVAILABLE:
    _logger.info("SAMARA adapter configured")
else:
    _logger.debug("SAMARA adapter not configured")
