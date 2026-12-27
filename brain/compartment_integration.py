"""Compartment integration for OKTIMAS.

Compartment (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/compartment/compartment

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMPARTMENT_URL',)
_COMPARTMENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMPARTMENT_ENDPOINT = _val
        break
_COMPARTMENT_AVAILABLE = bool(_COMPARTMENT_ENDPOINT)
_COMPARTMENT_IMPORT_ERROR = None if _COMPARTMENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Compartment adapter"
)


_logger = logging.getLogger("oktimas.compartment")


def is_compartment_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMPARTMENT_AVAILABLE


def compartment_memory_add(text: str, namespace: str = "compartment") -> str:
    """Store a note in the OKTIMAS memory layer under the Compartment namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def compartment_memory_search(query: str, namespace: str = "compartment", k: int = 3) -> list:
    """Search OKTIMAS memory for Compartment notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def compartment_get_info() -> dict:
    """Return Compartment integration info for discovery/registry."""
    return {
        "name": "Compartment",
        "repo": "https://github.com/compartment/compartment",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMPARTMENT_AVAILABLE,
        "load_error": _COMPARTMENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_compartment_available",
            "compartment_memory_add",
            "compartment_memory_search",
        ],
    }


__all__ = [
    "is_compartment_available",
    "compartment_memory_add",
    "compartment_memory_search",
    "compartment_get_info",
]

if _COMPARTMENT_AVAILABLE:
    _logger.info("Compartment adapter configured")
else:
    _logger.debug("Compartment adapter not configured")
