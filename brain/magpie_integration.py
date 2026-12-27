"""magpie integration for OKTIMAS.

magpie (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yetone/magpie

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAGPIE_URL',)
_MAGPIE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGPIE_ENDPOINT = _val
        break
_MAGPIE_AVAILABLE = bool(_MAGPIE_ENDPOINT)
_MAGPIE_IMPORT_ERROR = None if _MAGPIE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the magpie adapter"
)


_logger = logging.getLogger("oktimas.magpie")


def is_magpie_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGPIE_AVAILABLE


def magpie_memory_add(text: str, namespace: str = "magpie") -> str:
    """Store a note in the OKTIMAS memory layer under the magpie namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magpie_memory_search(query: str, namespace: str = "magpie", k: int = 3) -> list:
    """Search OKTIMAS memory for magpie notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magpie_get_info() -> dict:
    """Return magpie integration info for discovery/registry."""
    return {
        "name": "magpie",
        "repo": "https://github.com/yetone/magpie",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAGPIE_AVAILABLE,
        "load_error": _MAGPIE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magpie_available",
            "magpie_memory_add",
            "magpie_memory_search",
        ],
    }


__all__ = [
    "is_magpie_available",
    "magpie_memory_add",
    "magpie_memory_search",
    "magpie_get_info",
]

if _MAGPIE_AVAILABLE:
    _logger.info("magpie adapter configured")
else:
    _logger.debug("magpie adapter not configured")
