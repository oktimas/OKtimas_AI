"""mudler/LocalAI integration for OKTIMAS.

mudler/LocalAI (unverified) [1241] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mudler/LocalAI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LOCALAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOCALAI_ENDPOINT = _val
        break
_LOCALAI_AVAILABLE = bool(_LOCALAI_ENDPOINT)
_LOCALAI_IMPORT_ERROR = None if _LOCALAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mudler/LocalAI adapter"
)


_logger = logging.getLogger("oktimas.localai")


def is_localai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOCALAI_AVAILABLE


def localai_memory_add(text: str, namespace: str = "localai") -> str:
    """Store a note in the OKTIMAS memory layer under the mudler/LocalAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def localai_memory_search(query: str, namespace: str = "localai", k: int = 3) -> list:
    """Search OKTIMAS memory for mudler/LocalAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def localai_get_info() -> dict:
    """Return mudler/LocalAI integration info for discovery/registry."""
    return {
        "name": "mudler/LocalAI",
        "repo": "https://github.com/mudler/LocalAI",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOCALAI_AVAILABLE,
        "load_error": _LOCALAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_localai_available",
            "localai_memory_add",
            "localai_memory_search",
        ],
    }


__all__ = [
    "is_localai_available",
    "localai_memory_add",
    "localai_memory_search",
    "localai_get_info",
]

if _LOCALAI_AVAILABLE:
    _logger.info("mudler/LocalAI adapter configured")
else:
    _logger.debug("mudler/LocalAI adapter not configured")
