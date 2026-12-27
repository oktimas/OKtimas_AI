"""LegalMind integration for OKTIMAS.

LegalMind (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mwasifanwar/legalmind

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEGALMIND_URL',)
_LEGALMIND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEGALMIND_ENDPOINT = _val
        break
_LEGALMIND_AVAILABLE = bool(_LEGALMIND_ENDPOINT)
_LEGALMIND_IMPORT_ERROR = None if _LEGALMIND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LegalMind adapter"
)


_logger = logging.getLogger("oktimas.legalmind")


def is_legalmind_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEGALMIND_AVAILABLE


def legalmind_memory_add(text: str, namespace: str = "legalmind") -> str:
    """Store a note in the OKTIMAS memory layer under the LegalMind namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def legalmind_memory_search(query: str, namespace: str = "legalmind", k: int = 3) -> list:
    """Search OKTIMAS memory for LegalMind notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def legalmind_get_info() -> dict:
    """Return LegalMind integration info for discovery/registry."""
    return {
        "name": "LegalMind",
        "repo": "https://github.com/mwasifanwar/legalmind",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEGALMIND_AVAILABLE,
        "load_error": _LEGALMIND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_legalmind_available",
            "legalmind_memory_add",
            "legalmind_memory_search",
        ],
    }


__all__ = [
    "is_legalmind_available",
    "legalmind_memory_add",
    "legalmind_memory_search",
    "legalmind_get_info",
]

if _LEGALMIND_AVAILABLE:
    _logger.info("LegalMind adapter configured")
else:
    _logger.debug("LegalMind adapter not configured")
