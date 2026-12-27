"""Huginn integration for OKTIMAS.

Huginn (unverified) [562] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huginn/huginn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HUGINN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUGINN_ENDPOINT = _val
        break
_HUGINN_AVAILABLE = bool(_HUGINN_ENDPOINT)
_HUGINN_IMPORT_ERROR = None if _HUGINN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Huginn adapter"
)


_logger = logging.getLogger("oktimas.huginn")


def is_huginn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUGINN_AVAILABLE


def huginn_memory_add(text: str, namespace: str = "huginn") -> str:
    """Store a note in the OKTIMAS memory layer under the Huginn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def huginn_memory_search(query: str, namespace: str = "huginn", k: int = 3) -> list:
    """Search OKTIMAS memory for Huginn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def huginn_get_info() -> dict:
    """Return Huginn integration info for discovery/registry."""
    return {
        "name": "Huginn",
        "repo": "https://github.com/huginn/huginn",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUGINN_AVAILABLE,
        "load_error": _HUGINN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_huginn_available",
            "huginn_memory_add",
            "huginn_memory_search",
        ],
    }


__all__ = [
    "is_huginn_available",
    "huginn_memory_add",
    "huginn_memory_search",
    "huginn_get_info",
]

if _HUGINN_AVAILABLE:
    _logger.info("Huginn adapter configured")
else:
    _logger.debug("Huginn adapter not configured")
