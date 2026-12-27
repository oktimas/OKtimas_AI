"""GiveWP/give integration for OKTIMAS.

GiveWP/give (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GiveWP/give

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GIVEWP_GIVE_URL',)
_GIVEWP_GIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GIVEWP_GIVE_ENDPOINT = _val
        break
_GIVEWP_GIVE_AVAILABLE = bool(_GIVEWP_GIVE_ENDPOINT)
_GIVEWP_GIVE_IMPORT_ERROR = None if _GIVEWP_GIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GiveWP/give adapter"
)


_logger = logging.getLogger("oktimas.givewp_give")


def is_givewp_give_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GIVEWP_GIVE_AVAILABLE


def givewp_give_memory_add(text: str, namespace: str = "givewp_give") -> str:
    """Store a note in the OKTIMAS memory layer under the GiveWP/give namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def givewp_give_memory_search(query: str, namespace: str = "givewp_give", k: int = 3) -> list:
    """Search OKTIMAS memory for GiveWP/give notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def givewp_give_get_info() -> dict:
    """Return GiveWP/give integration info for discovery/registry."""
    return {
        "name": "GiveWP/give",
        "repo": "https://github.com/GiveWP/give",
        "license": "unverified",
        "kind": "adapter",
        "available": _GIVEWP_GIVE_AVAILABLE,
        "load_error": _GIVEWP_GIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_givewp_give_available",
            "givewp_give_memory_add",
            "givewp_give_memory_search",
        ],
    }


__all__ = [
    "is_givewp_give_available",
    "givewp_give_memory_add",
    "givewp_give_memory_search",
    "givewp_give_get_info",
]

if _GIVEWP_GIVE_AVAILABLE:
    _logger.info("GiveWP/give adapter configured")
else:
    _logger.debug("GiveWP/give adapter not configured")
