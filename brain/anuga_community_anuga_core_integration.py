"""anuga-community/anuga_core integration for OKTIMAS.

anuga-community/anuga_core (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anuga-community/anuga_core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANUGA_COMMUNITY_ANUGA_CORE_URL',)
_ANUGA_COMMUNITY_ANUGA_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANUGA_COMMUNITY_ANUGA_CORE_ENDPOINT = _val
        break
_ANUGA_COMMUNITY_ANUGA_CORE_AVAILABLE = bool(_ANUGA_COMMUNITY_ANUGA_CORE_ENDPOINT)
_ANUGA_COMMUNITY_ANUGA_CORE_IMPORT_ERROR = None if _ANUGA_COMMUNITY_ANUGA_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anuga-community/anuga_core adapter"
)


_logger = logging.getLogger("oktimas.anuga_community_anuga_core")


def is_anuga_community_anuga_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANUGA_COMMUNITY_ANUGA_CORE_AVAILABLE


def anuga_community_anuga_core_memory_add(text: str, namespace: str = "anuga_community_anuga_core") -> str:
    """Store a note in the OKTIMAS memory layer under the anuga-community/anuga_core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anuga_community_anuga_core_memory_search(query: str, namespace: str = "anuga_community_anuga_core", k: int = 3) -> list:
    """Search OKTIMAS memory for anuga-community/anuga_core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anuga_community_anuga_core_get_info() -> dict:
    """Return anuga-community/anuga_core integration info for discovery/registry."""
    return {
        "name": "anuga-community/anuga_core",
        "repo": "https://github.com/anuga-community/anuga_core",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANUGA_COMMUNITY_ANUGA_CORE_AVAILABLE,
        "load_error": _ANUGA_COMMUNITY_ANUGA_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anuga_community_anuga_core_available",
            "anuga_community_anuga_core_memory_add",
            "anuga_community_anuga_core_memory_search",
        ],
    }


__all__ = [
    "is_anuga_community_anuga_core_available",
    "anuga_community_anuga_core_memory_add",
    "anuga_community_anuga_core_memory_search",
    "anuga_community_anuga_core_get_info",
]

if _ANUGA_COMMUNITY_ANUGA_CORE_AVAILABLE:
    _logger.info("anuga-community/anuga_core adapter configured")
else:
    _logger.debug("anuga-community/anuga_core adapter not configured")
