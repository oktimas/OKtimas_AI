"""PurpleLlama integration for OKTIMAS.

PurpleLlama (unverified) [1189] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meta-llama/PurpleLlama

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PURPLELLAMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PURPLELLAMA_ENDPOINT = _val
        break
_PURPLELLAMA_AVAILABLE = bool(_PURPLELLAMA_ENDPOINT)
_PURPLELLAMA_IMPORT_ERROR = None if _PURPLELLAMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PurpleLlama adapter"
)


_logger = logging.getLogger("oktimas.purplellama")


def is_purplellama_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PURPLELLAMA_AVAILABLE


def purplellama_memory_add(text: str, namespace: str = "purplellama") -> str:
    """Store a note in the OKTIMAS memory layer under the PurpleLlama namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def purplellama_memory_search(query: str, namespace: str = "purplellama", k: int = 3) -> list:
    """Search OKTIMAS memory for PurpleLlama notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def purplellama_get_info() -> dict:
    """Return PurpleLlama integration info for discovery/registry."""
    return {
        "name": "PurpleLlama",
        "repo": "https://github.com/meta-llama/PurpleLlama",
        "license": "unverified",
        "kind": "adapter",
        "available": _PURPLELLAMA_AVAILABLE,
        "load_error": _PURPLELLAMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_purplellama_available",
            "purplellama_memory_add",
            "purplellama_memory_search",
        ],
    }


__all__ = [
    "is_purplellama_available",
    "purplellama_memory_add",
    "purplellama_memory_search",
    "purplellama_get_info",
]

if _PURPLELLAMA_AVAILABLE:
    _logger.info("PurpleLlama adapter configured")
else:
    _logger.debug("PurpleLlama adapter not configured")
