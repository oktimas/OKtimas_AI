"""micmacIGN/micmac integration for OKTIMAS.

micmacIGN/micmac (unverified) [1272] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/micmacIGN/micmac

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MICMAC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MICMAC_ENDPOINT = _val
        break
_MICMAC_AVAILABLE = bool(_MICMAC_ENDPOINT)
_MICMAC_IMPORT_ERROR = None if _MICMAC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the micmacIGN/micmac adapter"
)


_logger = logging.getLogger("oktimas.micmac")


def is_micmac_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MICMAC_AVAILABLE


def micmac_memory_add(text: str, namespace: str = "micmac") -> str:
    """Store a note in the OKTIMAS memory layer under the micmacIGN/micmac namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def micmac_memory_search(query: str, namespace: str = "micmac", k: int = 3) -> list:
    """Search OKTIMAS memory for micmacIGN/micmac notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def micmac_get_info() -> dict:
    """Return micmacIGN/micmac integration info for discovery/registry."""
    return {
        "name": "micmacIGN/micmac",
        "repo": "https://github.com/micmacIGN/micmac",
        "license": "unverified",
        "kind": "adapter",
        "available": _MICMAC_AVAILABLE,
        "load_error": _MICMAC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_micmac_available",
            "micmac_memory_add",
            "micmac_memory_search",
        ],
    }


__all__ = [
    "is_micmac_available",
    "micmac_memory_add",
    "micmac_memory_search",
    "micmac_get_info",
]

if _MICMAC_AVAILABLE:
    _logger.info("micmacIGN/micmac adapter configured")
else:
    _logger.debug("micmacIGN/micmac adapter not configured")
