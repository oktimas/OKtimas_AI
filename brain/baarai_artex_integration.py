"""ARTEX integration for OKTIMAS.

ARTEX (license AGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/baarai/artex

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BAARAI_ARTEX_URL',)
_BAARAI_ARTEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAARAI_ARTEX_ENDPOINT = _val
        break
_BAARAI_ARTEX_AVAILABLE = bool(_BAARAI_ARTEX_ENDPOINT)
_BAARAI_ARTEX_IMPORT_ERROR = None if _BAARAI_ARTEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ARTEX adapter"
)


_logger = logging.getLogger("oktimas.baarai_artex")


def is_baarai_artex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAARAI_ARTEX_AVAILABLE


def baarai_artex_memory_add(text: str, namespace: str = "baarai_artex") -> str:
    """Store a note in the OKTIMAS memory layer under the ARTEX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def baarai_artex_memory_search(query: str, namespace: str = "baarai_artex", k: int = 3) -> list:
    """Search OKTIMAS memory for ARTEX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def baarai_artex_get_info() -> dict:
    """Return ARTEX integration info for discovery/registry."""
    return {
        "name": "ARTEX",
        "repo": "https://github.com/baarai/artex",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _BAARAI_ARTEX_AVAILABLE,
        "load_error": _BAARAI_ARTEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_baarai_artex_available",
            "baarai_artex_memory_add",
            "baarai_artex_memory_search",
        ],
    }


__all__ = [
    "is_baarai_artex_available",
    "baarai_artex_memory_add",
    "baarai_artex_memory_search",
    "baarai_artex_get_info",
]

if _BAARAI_ARTEX_AVAILABLE:
    _logger.info("ARTEX adapter configured")
else:
    _logger.debug("ARTEX adapter not configured")
