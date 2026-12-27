"""Sesame CSM integration for OKTIMAS.

Sesame CSM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sesameailabs/csm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SESAME_CSM_URL',)
_SESAME_CSM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SESAME_CSM_ENDPOINT = _val
        break
_SESAME_CSM_AVAILABLE = bool(_SESAME_CSM_ENDPOINT)
_SESAME_CSM_IMPORT_ERROR = None if _SESAME_CSM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sesame CSM adapter"
)


_logger = logging.getLogger("oktimas.sesame_csm")


def is_sesame_csm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SESAME_CSM_AVAILABLE


def sesame_csm_memory_add(text: str, namespace: str = "sesame_csm") -> str:
    """Store a note in the OKTIMAS memory layer under the Sesame CSM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sesame_csm_memory_search(query: str, namespace: str = "sesame_csm", k: int = 3) -> list:
    """Search OKTIMAS memory for Sesame CSM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sesame_csm_get_info() -> dict:
    """Return Sesame CSM integration info for discovery/registry."""
    return {
        "name": "Sesame CSM",
        "repo": "https://github.com/sesameailabs/csm",
        "license": "unverified",
        "kind": "adapter",
        "available": _SESAME_CSM_AVAILABLE,
        "load_error": _SESAME_CSM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sesame_csm_available",
            "sesame_csm_memory_add",
            "sesame_csm_memory_search",
        ],
    }


__all__ = [
    "is_sesame_csm_available",
    "sesame_csm_memory_add",
    "sesame_csm_memory_search",
    "sesame_csm_get_info",
]

if _SESAME_CSM_AVAILABLE:
    _logger.info("Sesame CSM adapter configured")
else:
    _logger.debug("Sesame CSM adapter not configured")
