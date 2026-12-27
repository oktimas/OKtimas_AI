"""bloop integration for OKTIMAS.

bloop (Apache-2.0) [12] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BloopAI/bloop

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLOOP_URL',)
_BLOOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLOOP_ENDPOINT = _val
        break
_BLOOP_AVAILABLE = bool(_BLOOP_ENDPOINT)
_BLOOP_IMPORT_ERROR = None if _BLOOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bloop adapter"
)


_logger = logging.getLogger("oktimas.bloop")


def is_bloop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLOOP_AVAILABLE


def bloop_memory_add(text: str, namespace: str = "bloop") -> str:
    """Store a note in the OKTIMAS memory layer under the bloop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bloop_memory_search(query: str, namespace: str = "bloop", k: int = 3) -> list:
    """Search OKTIMAS memory for bloop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bloop_get_info() -> dict:
    """Return bloop integration info for discovery/registry."""
    return {
        "name": "bloop",
        "repo": "https://github.com/BloopAI/bloop",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _BLOOP_AVAILABLE,
        "load_error": _BLOOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bloop_available",
            "bloop_memory_add",
            "bloop_memory_search",
        ],
    }


__all__ = [
    "is_bloop_available",
    "bloop_memory_add",
    "bloop_memory_search",
    "bloop_get_info",
]

if _BLOOP_AVAILABLE:
    _logger.info("bloop adapter configured")
else:
    _logger.debug("bloop adapter not configured")
