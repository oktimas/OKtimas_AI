"""Scintirete integration for OKTIMAS.

Scintirete (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scintirete/scintirete

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCINTIRETE_URL',)
_SCINTIRETE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCINTIRETE_ENDPOINT = _val
        break
_SCINTIRETE_AVAILABLE = bool(_SCINTIRETE_ENDPOINT)
_SCINTIRETE_IMPORT_ERROR = None if _SCINTIRETE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Scintirete adapter"
)


_logger = logging.getLogger("oktimas.scintirete")


def is_scintirete_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCINTIRETE_AVAILABLE


def scintirete_memory_add(text: str, namespace: str = "scintirete") -> str:
    """Store a note in the OKTIMAS memory layer under the Scintirete namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scintirete_memory_search(query: str, namespace: str = "scintirete", k: int = 3) -> list:
    """Search OKTIMAS memory for Scintirete notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scintirete_get_info() -> dict:
    """Return Scintirete integration info for discovery/registry."""
    return {
        "name": "Scintirete",
        "repo": "https://github.com/scintirete/scintirete",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCINTIRETE_AVAILABLE,
        "load_error": _SCINTIRETE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scintirete_available",
            "scintirete_memory_add",
            "scintirete_memory_search",
        ],
    }


__all__ = [
    "is_scintirete_available",
    "scintirete_memory_add",
    "scintirete_memory_search",
    "scintirete_get_info",
]

if _SCINTIRETE_AVAILABLE:
    _logger.info("Scintirete adapter configured")
else:
    _logger.debug("Scintirete adapter not configured")
