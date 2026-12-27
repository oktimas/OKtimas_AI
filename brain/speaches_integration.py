"""Speaches integration for OKTIMAS.

Speaches (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/speaches-ai/speaches

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPEACHES_URL',)
_SPEACHES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPEACHES_ENDPOINT = _val
        break
_SPEACHES_AVAILABLE = bool(_SPEACHES_ENDPOINT)
_SPEACHES_IMPORT_ERROR = None if _SPEACHES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Speaches adapter"
)


_logger = logging.getLogger("oktimas.speaches")


def is_speaches_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPEACHES_AVAILABLE


def speaches_memory_add(text: str, namespace: str = "speaches") -> str:
    """Store a note in the OKTIMAS memory layer under the Speaches namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def speaches_memory_search(query: str, namespace: str = "speaches", k: int = 3) -> list:
    """Search OKTIMAS memory for Speaches notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def speaches_get_info() -> dict:
    """Return Speaches integration info for discovery/registry."""
    return {
        "name": "Speaches",
        "repo": "https://github.com/speaches-ai/speaches",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPEACHES_AVAILABLE,
        "load_error": _SPEACHES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_speaches_available",
            "speaches_memory_add",
            "speaches_memory_search",
        ],
    }


__all__ = [
    "is_speaches_available",
    "speaches_memory_add",
    "speaches_memory_search",
    "speaches_get_info",
]

if _SPEACHES_AVAILABLE:
    _logger.info("Speaches adapter configured")
else:
    _logger.debug("Speaches adapter not configured")
