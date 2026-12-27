"""Dia integration for OKTIMAS.

Dia (unverified) [183] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nari-labs/dia

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIA_URL',)
_DIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIA_ENDPOINT = _val
        break
_DIA_AVAILABLE = bool(_DIA_ENDPOINT)
_DIA_IMPORT_ERROR = None if _DIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dia adapter"
)


_logger = logging.getLogger("oktimas.dia")


def is_dia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIA_AVAILABLE


def dia_memory_add(text: str, namespace: str = "dia") -> str:
    """Store a note in the OKTIMAS memory layer under the Dia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dia_memory_search(query: str, namespace: str = "dia", k: int = 3) -> list:
    """Search OKTIMAS memory for Dia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dia_get_info() -> dict:
    """Return Dia integration info for discovery/registry."""
    return {
        "name": "Dia",
        "repo": "https://github.com/nari-labs/dia",
        "license": "unverified",
        "kind": "adapter",
        "available": _DIA_AVAILABLE,
        "load_error": _DIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dia_available",
            "dia_memory_add",
            "dia_memory_search",
        ],
    }


__all__ = [
    "is_dia_available",
    "dia_memory_add",
    "dia_memory_search",
    "dia_get_info",
]

if _DIA_AVAILABLE:
    _logger.info("Dia adapter configured")
else:
    _logger.debug("Dia adapter not configured")
