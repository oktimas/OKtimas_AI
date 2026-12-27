"""suparagent integration for OKTIMAS.

suparagent (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anil-matcha/suparagent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANIL_MATCHA_SUPARAGENT_URL',)
_ANIL_MATCHA_SUPARAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANIL_MATCHA_SUPARAGENT_ENDPOINT = _val
        break
_ANIL_MATCHA_SUPARAGENT_AVAILABLE = bool(_ANIL_MATCHA_SUPARAGENT_ENDPOINT)
_ANIL_MATCHA_SUPARAGENT_IMPORT_ERROR = None if _ANIL_MATCHA_SUPARAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the suparagent adapter"
)


_logger = logging.getLogger("oktimas.anil_matcha_suparagent")


def is_anil_matcha_suparagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANIL_MATCHA_SUPARAGENT_AVAILABLE


def anil_matcha_suparagent_memory_add(text: str, namespace: str = "anil_matcha_suparagent") -> str:
    """Store a note in the OKTIMAS memory layer under the suparagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anil_matcha_suparagent_memory_search(query: str, namespace: str = "anil_matcha_suparagent", k: int = 3) -> list:
    """Search OKTIMAS memory for suparagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anil_matcha_suparagent_get_info() -> dict:
    """Return suparagent integration info for discovery/registry."""
    return {
        "name": "suparagent",
        "repo": "https://github.com/anil-matcha/suparagent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ANIL_MATCHA_SUPARAGENT_AVAILABLE,
        "load_error": _ANIL_MATCHA_SUPARAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anil_matcha_suparagent_available",
            "anil_matcha_suparagent_memory_add",
            "anil_matcha_suparagent_memory_search",
        ],
    }


__all__ = [
    "is_anil_matcha_suparagent_available",
    "anil_matcha_suparagent_memory_add",
    "anil_matcha_suparagent_memory_search",
    "anil_matcha_suparagent_get_info",
]

if _ANIL_MATCHA_SUPARAGENT_AVAILABLE:
    _logger.info("suparagent adapter configured")
else:
    _logger.debug("suparagent adapter not configured")
