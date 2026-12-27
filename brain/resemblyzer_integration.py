"""Resemblyzer integration for OKTIMAS.

Resemblyzer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/resemble-ai/resemblyzer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RESEMBLYZER_URL',)
_RESEMBLYZER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RESEMBLYZER_ENDPOINT = _val
        break
_RESEMBLYZER_AVAILABLE = bool(_RESEMBLYZER_ENDPOINT)
_RESEMBLYZER_IMPORT_ERROR = None if _RESEMBLYZER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Resemblyzer adapter"
)


_logger = logging.getLogger("oktimas.resemblyzer")


def is_resemblyzer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RESEMBLYZER_AVAILABLE


def resemblyzer_memory_add(text: str, namespace: str = "resemblyzer") -> str:
    """Store a note in the OKTIMAS memory layer under the Resemblyzer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def resemblyzer_memory_search(query: str, namespace: str = "resemblyzer", k: int = 3) -> list:
    """Search OKTIMAS memory for Resemblyzer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def resemblyzer_get_info() -> dict:
    """Return Resemblyzer integration info for discovery/registry."""
    return {
        "name": "Resemblyzer",
        "repo": "https://github.com/resemble-ai/resemblyzer",
        "license": "unverified",
        "kind": "adapter",
        "available": _RESEMBLYZER_AVAILABLE,
        "load_error": _RESEMBLYZER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_resemblyzer_available",
            "resemblyzer_memory_add",
            "resemblyzer_memory_search",
        ],
    }


__all__ = [
    "is_resemblyzer_available",
    "resemblyzer_memory_add",
    "resemblyzer_memory_search",
    "resemblyzer_get_info",
]

if _RESEMBLYZER_AVAILABLE:
    _logger.info("Resemblyzer adapter configured")
else:
    _logger.debug("Resemblyzer adapter not configured")
