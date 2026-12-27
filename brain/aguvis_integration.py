"""Aguvis integration for OKTIMAS.

Aguvis (unverified) [5] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xlang-ai/aguvis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGUVIS_URL',)
_AGUVIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGUVIS_ENDPOINT = _val
        break
_AGUVIS_AVAILABLE = bool(_AGUVIS_ENDPOINT)
_AGUVIS_IMPORT_ERROR = None if _AGUVIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Aguvis adapter"
)


_logger = logging.getLogger("oktimas.aguvis")


def is_aguvis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGUVIS_AVAILABLE


def aguvis_memory_add(text: str, namespace: str = "aguvis") -> str:
    """Store a note in the OKTIMAS memory layer under the Aguvis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aguvis_memory_search(query: str, namespace: str = "aguvis", k: int = 3) -> list:
    """Search OKTIMAS memory for Aguvis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aguvis_get_info() -> dict:
    """Return Aguvis integration info for discovery/registry."""
    return {
        "name": "Aguvis",
        "repo": "https://github.com/xlang-ai/aguvis",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGUVIS_AVAILABLE,
        "load_error": _AGUVIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aguvis_available",
            "aguvis_memory_add",
            "aguvis_memory_search",
        ],
    }


__all__ = [
    "is_aguvis_available",
    "aguvis_memory_add",
    "aguvis_memory_search",
    "aguvis_get_info",
]

if _AGUVIS_AVAILABLE:
    _logger.info("Aguvis adapter configured")
else:
    _logger.debug("Aguvis adapter not configured")
