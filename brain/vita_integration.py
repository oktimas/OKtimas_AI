"""VITA integration for OKTIMAS.

VITA (unverified) [204] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/VITA-MLLM/VITA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VITA_URL',)
_VITA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VITA_ENDPOINT = _val
        break
_VITA_AVAILABLE = bool(_VITA_ENDPOINT)
_VITA_IMPORT_ERROR = None if _VITA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VITA adapter"
)


_logger = logging.getLogger("oktimas.vita")


def is_vita_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VITA_AVAILABLE


def vita_memory_add(text: str, namespace: str = "vita") -> str:
    """Store a note in the OKTIMAS memory layer under the VITA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vita_memory_search(query: str, namespace: str = "vita", k: int = 3) -> list:
    """Search OKTIMAS memory for VITA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vita_get_info() -> dict:
    """Return VITA integration info for discovery/registry."""
    return {
        "name": "VITA",
        "repo": "https://github.com/VITA-MLLM/VITA",
        "license": "unverified",
        "kind": "adapter",
        "available": _VITA_AVAILABLE,
        "load_error": _VITA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vita_available",
            "vita_memory_add",
            "vita_memory_search",
        ],
    }


__all__ = [
    "is_vita_available",
    "vita_memory_add",
    "vita_memory_search",
    "vita_get_info",
]

if _VITA_AVAILABLE:
    _logger.info("VITA adapter configured")
else:
    _logger.debug("VITA adapter not configured")
