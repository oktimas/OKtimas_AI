"""transferlearning integration for OKTIMAS.

transferlearning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jindongwang/transferlearning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRANSFERLEARNING_URL',)
_TRANSFERLEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRANSFERLEARNING_ENDPOINT = _val
        break
_TRANSFERLEARNING_AVAILABLE = bool(_TRANSFERLEARNING_ENDPOINT)
_TRANSFERLEARNING_IMPORT_ERROR = None if _TRANSFERLEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the transferlearning adapter"
)


_logger = logging.getLogger("oktimas.transferlearning")


def is_transferlearning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRANSFERLEARNING_AVAILABLE


def transferlearning_memory_add(text: str, namespace: str = "transferlearning") -> str:
    """Store a note in the OKTIMAS memory layer under the transferlearning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def transferlearning_memory_search(query: str, namespace: str = "transferlearning", k: int = 3) -> list:
    """Search OKTIMAS memory for transferlearning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def transferlearning_get_info() -> dict:
    """Return transferlearning integration info for discovery/registry."""
    return {
        "name": "transferlearning",
        "repo": "https://github.com/jindongwang/transferlearning",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRANSFERLEARNING_AVAILABLE,
        "load_error": _TRANSFERLEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_transferlearning_available",
            "transferlearning_memory_add",
            "transferlearning_memory_search",
        ],
    }


__all__ = [
    "is_transferlearning_available",
    "transferlearning_memory_add",
    "transferlearning_memory_search",
    "transferlearning_get_info",
]

if _TRANSFERLEARNING_AVAILABLE:
    _logger.info("transferlearning adapter configured")
else:
    _logger.debug("transferlearning adapter not configured")
