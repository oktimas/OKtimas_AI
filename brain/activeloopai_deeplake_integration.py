"""deeplake integration for OKTIMAS.

deeplake (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/activeloopai/deeplake

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACTIVELOOPAI_DEEPLAKE_URL',)
_ACTIVELOOPAI_DEEPLAKE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACTIVELOOPAI_DEEPLAKE_ENDPOINT = _val
        break
_ACTIVELOOPAI_DEEPLAKE_AVAILABLE = bool(_ACTIVELOOPAI_DEEPLAKE_ENDPOINT)
_ACTIVELOOPAI_DEEPLAKE_IMPORT_ERROR = None if _ACTIVELOOPAI_DEEPLAKE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deeplake adapter"
)


_logger = logging.getLogger("oktimas.activeloopai_deeplake")


def is_activeloopai_deeplake_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACTIVELOOPAI_DEEPLAKE_AVAILABLE


def activeloopai_deeplake_memory_add(text: str, namespace: str = "activeloopai_deeplake") -> str:
    """Store a note in the OKTIMAS memory layer under the deeplake namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def activeloopai_deeplake_memory_search(query: str, namespace: str = "activeloopai_deeplake", k: int = 3) -> list:
    """Search OKTIMAS memory for deeplake notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def activeloopai_deeplake_get_info() -> dict:
    """Return deeplake integration info for discovery/registry."""
    return {
        "name": "deeplake",
        "repo": "https://github.com/activeloopai/deeplake",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ACTIVELOOPAI_DEEPLAKE_AVAILABLE,
        "load_error": _ACTIVELOOPAI_DEEPLAKE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_activeloopai_deeplake_available",
            "activeloopai_deeplake_memory_add",
            "activeloopai_deeplake_memory_search",
        ],
    }


__all__ = [
    "is_activeloopai_deeplake_available",
    "activeloopai_deeplake_memory_add",
    "activeloopai_deeplake_memory_search",
    "activeloopai_deeplake_get_info",
]

if _ACTIVELOOPAI_DEEPLAKE_AVAILABLE:
    _logger.info("deeplake adapter configured")
else:
    _logger.debug("deeplake adapter not configured")
