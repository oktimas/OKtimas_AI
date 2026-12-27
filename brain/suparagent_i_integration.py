"""suparagent integration for OKTIMAS.

suparagent (Apache-2.0) [43] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Anil-matcha/suparagent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPARAGENT_I_URL',)
_SUPARAGENT_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPARAGENT_I_ENDPOINT = _val
        break
_SUPARAGENT_I_AVAILABLE = bool(_SUPARAGENT_I_ENDPOINT)
_SUPARAGENT_I_IMPORT_ERROR = None if _SUPARAGENT_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the suparagent adapter"
)


_logger = logging.getLogger("oktimas.suparagent_i")


def is_suparagent_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPARAGENT_I_AVAILABLE


def suparagent_i_memory_add(text: str, namespace: str = "suparagent_i") -> str:
    """Store a note in the OKTIMAS memory layer under the suparagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def suparagent_i_memory_search(query: str, namespace: str = "suparagent_i", k: int = 3) -> list:
    """Search OKTIMAS memory for suparagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def suparagent_i_get_info() -> dict:
    """Return suparagent integration info for discovery/registry."""
    return {
        "name": "suparagent",
        "repo": "https://github.com/Anil-matcha/suparagent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SUPARAGENT_I_AVAILABLE,
        "load_error": _SUPARAGENT_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_suparagent_i_available",
            "suparagent_i_memory_add",
            "suparagent_i_memory_search",
        ],
    }


__all__ = [
    "is_suparagent_i_available",
    "suparagent_i_memory_add",
    "suparagent_i_memory_search",
    "suparagent_i_get_info",
]

if _SUPARAGENT_I_AVAILABLE:
    _logger.info("suparagent adapter configured")
else:
    _logger.debug("suparagent adapter not configured")
