"""Vocos integration for OKTIMAS.

Vocos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gemelo-ai/vocos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOCOS_URL',)
_VOCOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOCOS_ENDPOINT = _val
        break
_VOCOS_AVAILABLE = bool(_VOCOS_ENDPOINT)
_VOCOS_IMPORT_ERROR = None if _VOCOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vocos adapter"
)


_logger = logging.getLogger("oktimas.vocos")


def is_vocos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOCOS_AVAILABLE


def vocos_memory_add(text: str, namespace: str = "vocos") -> str:
    """Store a note in the OKTIMAS memory layer under the Vocos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vocos_memory_search(query: str, namespace: str = "vocos", k: int = 3) -> list:
    """Search OKTIMAS memory for Vocos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vocos_get_info() -> dict:
    """Return Vocos integration info for discovery/registry."""
    return {
        "name": "Vocos",
        "repo": "https://github.com/gemelo-ai/vocos",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOCOS_AVAILABLE,
        "load_error": _VOCOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vocos_available",
            "vocos_memory_add",
            "vocos_memory_search",
        ],
    }


__all__ = [
    "is_vocos_available",
    "vocos_memory_add",
    "vocos_memory_search",
    "vocos_get_info",
]

if _VOCOS_AVAILABLE:
    _logger.info("Vocos adapter configured")
else:
    _logger.debug("Vocos adapter not configured")
