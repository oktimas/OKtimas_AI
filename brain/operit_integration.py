"""Operit integration for OKTIMAS.

Operit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aaswordman/operit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPERIT_URL',)
_OPERIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPERIT_ENDPOINT = _val
        break
_OPERIT_AVAILABLE = bool(_OPERIT_ENDPOINT)
_OPERIT_IMPORT_ERROR = None if _OPERIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Operit adapter"
)


_logger = logging.getLogger("oktimas.operit")


def is_operit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPERIT_AVAILABLE


def operit_memory_add(text: str, namespace: str = "operit") -> str:
    """Store a note in the OKTIMAS memory layer under the Operit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def operit_memory_search(query: str, namespace: str = "operit", k: int = 3) -> list:
    """Search OKTIMAS memory for Operit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def operit_get_info() -> dict:
    """Return Operit integration info for discovery/registry."""
    return {
        "name": "Operit",
        "repo": "https://github.com/aaswordman/operit",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPERIT_AVAILABLE,
        "load_error": _OPERIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_operit_available",
            "operit_memory_add",
            "operit_memory_search",
        ],
    }


__all__ = [
    "is_operit_available",
    "operit_memory_add",
    "operit_memory_search",
    "operit_get_info",
]

if _OPERIT_AVAILABLE:
    _logger.info("Operit adapter configured")
else:
    _logger.debug("Operit adapter not configured")
