"""Termix integration for OKTIMAS.

Termix (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Termix-SSH/Termix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TERMIX_URL',)
_TERMIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TERMIX_ENDPOINT = _val
        break
_TERMIX_AVAILABLE = bool(_TERMIX_ENDPOINT)
_TERMIX_IMPORT_ERROR = None if _TERMIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Termix adapter"
)


_logger = logging.getLogger("oktimas.termix")


def is_termix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TERMIX_AVAILABLE


def termix_memory_add(text: str, namespace: str = "termix") -> str:
    """Store a note in the OKTIMAS memory layer under the Termix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def termix_memory_search(query: str, namespace: str = "termix", k: int = 3) -> list:
    """Search OKTIMAS memory for Termix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def termix_get_info() -> dict:
    """Return Termix integration info for discovery/registry."""
    return {
        "name": "Termix",
        "repo": "https://github.com/Termix-SSH/Termix",
        "license": "unverified",
        "kind": "adapter",
        "available": _TERMIX_AVAILABLE,
        "load_error": _TERMIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_termix_available",
            "termix_memory_add",
            "termix_memory_search",
        ],
    }


__all__ = [
    "is_termix_available",
    "termix_memory_add",
    "termix_memory_search",
    "termix_get_info",
]

if _TERMIX_AVAILABLE:
    _logger.info("Termix adapter configured")
else:
    _logger.debug("Termix adapter not configured")
