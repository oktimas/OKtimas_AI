"""StableLM integration for OKTIMAS.

StableLM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stability-ai/stablelm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STABLELM_URL',)
_STABLELM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STABLELM_ENDPOINT = _val
        break
_STABLELM_AVAILABLE = bool(_STABLELM_ENDPOINT)
_STABLELM_IMPORT_ERROR = None if _STABLELM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the StableLM adapter"
)


_logger = logging.getLogger("oktimas.stablelm")


def is_stablelm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STABLELM_AVAILABLE


def stablelm_memory_add(text: str, namespace: str = "stablelm") -> str:
    """Store a note in the OKTIMAS memory layer under the StableLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stablelm_memory_search(query: str, namespace: str = "stablelm", k: int = 3) -> list:
    """Search OKTIMAS memory for StableLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stablelm_get_info() -> dict:
    """Return StableLM integration info for discovery/registry."""
    return {
        "name": "StableLM",
        "repo": "https://github.com/stability-ai/stablelm",
        "license": "unverified",
        "kind": "adapter",
        "available": _STABLELM_AVAILABLE,
        "load_error": _STABLELM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stablelm_available",
            "stablelm_memory_add",
            "stablelm_memory_search",
        ],
    }


__all__ = [
    "is_stablelm_available",
    "stablelm_memory_add",
    "stablelm_memory_search",
    "stablelm_get_info",
]

if _STABLELM_AVAILABLE:
    _logger.info("StableLM adapter configured")
else:
    _logger.debug("StableLM adapter not configured")
