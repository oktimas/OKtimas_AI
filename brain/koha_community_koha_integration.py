"""Koha-Community/Koha integration for OKTIMAS.

Koha-Community/Koha (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/koha-community/koha

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOHA_COMMUNITY_KOHA_URL',)
_KOHA_COMMUNITY_KOHA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOHA_COMMUNITY_KOHA_ENDPOINT = _val
        break
_KOHA_COMMUNITY_KOHA_AVAILABLE = bool(_KOHA_COMMUNITY_KOHA_ENDPOINT)
_KOHA_COMMUNITY_KOHA_IMPORT_ERROR = None if _KOHA_COMMUNITY_KOHA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Koha-Community/Koha adapter"
)


_logger = logging.getLogger("oktimas.koha_community_koha")


def is_koha_community_koha_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOHA_COMMUNITY_KOHA_AVAILABLE


def koha_community_koha_memory_add(text: str, namespace: str = "koha_community_koha") -> str:
    """Store a note in the OKTIMAS memory layer under the Koha-Community/Koha namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def koha_community_koha_memory_search(query: str, namespace: str = "koha_community_koha", k: int = 3) -> list:
    """Search OKTIMAS memory for Koha-Community/Koha notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def koha_community_koha_get_info() -> dict:
    """Return Koha-Community/Koha integration info for discovery/registry."""
    return {
        "name": "Koha-Community/Koha",
        "repo": "https://github.com/koha-community/koha",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOHA_COMMUNITY_KOHA_AVAILABLE,
        "load_error": _KOHA_COMMUNITY_KOHA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_koha_community_koha_available",
            "koha_community_koha_memory_add",
            "koha_community_koha_memory_search",
        ],
    }


__all__ = [
    "is_koha_community_koha_available",
    "koha_community_koha_memory_add",
    "koha_community_koha_memory_search",
    "koha_community_koha_get_info",
]

if _KOHA_COMMUNITY_KOHA_AVAILABLE:
    _logger.info("Koha-Community/Koha adapter configured")
else:
    _logger.debug("Koha-Community/Koha adapter not configured")
