"""toon integration for OKTIMAS.

toon (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/toon-format/toon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOON_URL',)
_TOON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOON_ENDPOINT = _val
        break
_TOON_AVAILABLE = bool(_TOON_ENDPOINT)
_TOON_IMPORT_ERROR = None if _TOON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the toon adapter"
)


_logger = logging.getLogger("oktimas.toon")


def is_toon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOON_AVAILABLE


def toon_memory_add(text: str, namespace: str = "toon") -> str:
    """Store a note in the OKTIMAS memory layer under the toon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def toon_memory_search(query: str, namespace: str = "toon", k: int = 3) -> list:
    """Search OKTIMAS memory for toon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def toon_get_info() -> dict:
    """Return toon integration info for discovery/registry."""
    return {
        "name": "toon",
        "repo": "https://github.com/toon-format/toon",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOON_AVAILABLE,
        "load_error": _TOON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_toon_available",
            "toon_memory_add",
            "toon_memory_search",
        ],
    }


__all__ = [
    "is_toon_available",
    "toon_memory_add",
    "toon_memory_search",
    "toon_get_info",
]

if _TOON_AVAILABLE:
    _logger.info("toon adapter configured")
else:
    _logger.debug("toon adapter not configured")
