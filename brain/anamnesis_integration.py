"""Anamnesis integration for OKTIMAS.

Anamnesis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/imchillin/Anamnesis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANAMNESIS_URL',)
_ANAMNESIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANAMNESIS_ENDPOINT = _val
        break
_ANAMNESIS_AVAILABLE = bool(_ANAMNESIS_ENDPOINT)
_ANAMNESIS_IMPORT_ERROR = None if _ANAMNESIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Anamnesis adapter"
)


_logger = logging.getLogger("oktimas.anamnesis")


def is_anamnesis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANAMNESIS_AVAILABLE


def anamnesis_memory_add(text: str, namespace: str = "anamnesis") -> str:
    """Store a note in the OKTIMAS memory layer under the Anamnesis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anamnesis_memory_search(query: str, namespace: str = "anamnesis", k: int = 3) -> list:
    """Search OKTIMAS memory for Anamnesis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anamnesis_get_info() -> dict:
    """Return Anamnesis integration info for discovery/registry."""
    return {
        "name": "Anamnesis",
        "repo": "https://github.com/imchillin/Anamnesis",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANAMNESIS_AVAILABLE,
        "load_error": _ANAMNESIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anamnesis_available",
            "anamnesis_memory_add",
            "anamnesis_memory_search",
        ],
    }


__all__ = [
    "is_anamnesis_available",
    "anamnesis_memory_add",
    "anamnesis_memory_search",
    "anamnesis_get_info",
]

if _ANAMNESIS_AVAILABLE:
    _logger.info("Anamnesis adapter configured")
else:
    _logger.debug("Anamnesis adapter not configured")
