"""suparagent integration for OKTIMAS.

suparagent (Apache-2.0) [43] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Anil-matcha/suparagent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPARAGENT_URL',)
_SUPARAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPARAGENT_ENDPOINT = _val
        break
_SUPARAGENT_AVAILABLE = bool(_SUPARAGENT_ENDPOINT)
_SUPARAGENT_IMPORT_ERROR = None if _SUPARAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the suparagent adapter"
)


_logger = logging.getLogger("oktimas.suparagent")


def is_suparagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPARAGENT_AVAILABLE


def suparagent_memory_add(text: str, namespace: str = "suparagent") -> str:
    """Store a note in the OKTIMAS memory layer under the suparagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def suparagent_memory_search(query: str, namespace: str = "suparagent", k: int = 3) -> list:
    """Search OKTIMAS memory for suparagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def suparagent_get_info() -> dict:
    """Return suparagent integration info for discovery/registry."""
    return {
        "name": "suparagent",
        "repo": "https://github.com/Anil-matcha/suparagent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SUPARAGENT_AVAILABLE,
        "load_error": _SUPARAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_suparagent_available",
            "suparagent_memory_add",
            "suparagent_memory_search",
        ],
    }


__all__ = [
    "is_suparagent_available",
    "suparagent_memory_add",
    "suparagent_memory_search",
    "suparagent_get_info",
]

if _SUPARAGENT_AVAILABLE:
    _logger.info("suparagent adapter configured")
else:
    _logger.debug("suparagent adapter not configured")
