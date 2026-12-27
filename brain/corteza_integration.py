"""Corteza integration for OKTIMAS.

Corteza (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cortezaproject/corteza

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CORTEZA_URL',)
_CORTEZA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORTEZA_ENDPOINT = _val
        break
_CORTEZA_AVAILABLE = bool(_CORTEZA_ENDPOINT)
_CORTEZA_IMPORT_ERROR = None if _CORTEZA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Corteza adapter"
)


_logger = logging.getLogger("oktimas.corteza")


def is_corteza_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORTEZA_AVAILABLE


def corteza_memory_add(text: str, namespace: str = "corteza") -> str:
    """Store a note in the OKTIMAS memory layer under the Corteza namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def corteza_memory_search(query: str, namespace: str = "corteza", k: int = 3) -> list:
    """Search OKTIMAS memory for Corteza notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def corteza_get_info() -> dict:
    """Return Corteza integration info for discovery/registry."""
    return {
        "name": "Corteza",
        "repo": "https://github.com/cortezaproject/corteza",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORTEZA_AVAILABLE,
        "load_error": _CORTEZA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_corteza_available",
            "corteza_memory_add",
            "corteza_memory_search",
        ],
    }


__all__ = [
    "is_corteza_available",
    "corteza_memory_add",
    "corteza_memory_search",
    "corteza_get_info",
]

if _CORTEZA_AVAILABLE:
    _logger.info("Corteza adapter configured")
else:
    _logger.debug("Corteza adapter not configured")
