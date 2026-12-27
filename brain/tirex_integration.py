"""TiRex integration for OKTIMAS.

TiRex (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nx-ai/tirex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIREX_URL',)
_TIREX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIREX_ENDPOINT = _val
        break
_TIREX_AVAILABLE = bool(_TIREX_ENDPOINT)
_TIREX_IMPORT_ERROR = None if _TIREX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TiRex adapter"
)


_logger = logging.getLogger("oktimas.tirex")


def is_tirex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIREX_AVAILABLE


def tirex_memory_add(text: str, namespace: str = "tirex") -> str:
    """Store a note in the OKTIMAS memory layer under the TiRex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tirex_memory_search(query: str, namespace: str = "tirex", k: int = 3) -> list:
    """Search OKTIMAS memory for TiRex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tirex_get_info() -> dict:
    """Return TiRex integration info for discovery/registry."""
    return {
        "name": "TiRex",
        "repo": "https://github.com/nx-ai/tirex",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIREX_AVAILABLE,
        "load_error": _TIREX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tirex_available",
            "tirex_memory_add",
            "tirex_memory_search",
        ],
    }


__all__ = [
    "is_tirex_available",
    "tirex_memory_add",
    "tirex_memory_search",
    "tirex_get_info",
]

if _TIREX_AVAILABLE:
    _logger.info("TiRex adapter configured")
else:
    _logger.debug("TiRex adapter not configured")
