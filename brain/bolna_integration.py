"""Bolna integration for OKTIMAS.

Bolna (unverified) [703] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bolna-ai/bolna

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BOLNA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOLNA_ENDPOINT = _val
        break
_BOLNA_AVAILABLE = bool(_BOLNA_ENDPOINT)
_BOLNA_IMPORT_ERROR = None if _BOLNA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bolna adapter"
)


_logger = logging.getLogger("oktimas.bolna")


def is_bolna_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOLNA_AVAILABLE


def bolna_memory_add(text: str, namespace: str = "bolna") -> str:
    """Store a note in the OKTIMAS memory layer under the Bolna namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bolna_memory_search(query: str, namespace: str = "bolna", k: int = 3) -> list:
    """Search OKTIMAS memory for Bolna notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bolna_get_info() -> dict:
    """Return Bolna integration info for discovery/registry."""
    return {
        "name": "Bolna",
        "repo": "https://github.com/bolna-ai/bolna",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOLNA_AVAILABLE,
        "load_error": _BOLNA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bolna_available",
            "bolna_memory_add",
            "bolna_memory_search",
        ],
    }


__all__ = [
    "is_bolna_available",
    "bolna_memory_add",
    "bolna_memory_search",
    "bolna_get_info",
]

if _BOLNA_AVAILABLE:
    _logger.info("Bolna adapter configured")
else:
    _logger.debug("Bolna adapter not configured")
