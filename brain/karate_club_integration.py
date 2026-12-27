"""Karate Club integration for OKTIMAS.

Karate Club (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/benedekrozemberczki/karateclub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KARATE_CLUB_URL',)
_KARATE_CLUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KARATE_CLUB_ENDPOINT = _val
        break
_KARATE_CLUB_AVAILABLE = bool(_KARATE_CLUB_ENDPOINT)
_KARATE_CLUB_IMPORT_ERROR = None if _KARATE_CLUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Karate Club adapter"
)


_logger = logging.getLogger("oktimas.karate_club")


def is_karate_club_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KARATE_CLUB_AVAILABLE


def karate_club_memory_add(text: str, namespace: str = "karate_club") -> str:
    """Store a note in the OKTIMAS memory layer under the Karate Club namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def karate_club_memory_search(query: str, namespace: str = "karate_club", k: int = 3) -> list:
    """Search OKTIMAS memory for Karate Club notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def karate_club_get_info() -> dict:
    """Return Karate Club integration info for discovery/registry."""
    return {
        "name": "Karate Club",
        "repo": "https://github.com/benedekrozemberczki/karateclub",
        "license": "unverified",
        "kind": "adapter",
        "available": _KARATE_CLUB_AVAILABLE,
        "load_error": _KARATE_CLUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_karate_club_available",
            "karate_club_memory_add",
            "karate_club_memory_search",
        ],
    }


__all__ = [
    "is_karate_club_available",
    "karate_club_memory_add",
    "karate_club_memory_search",
    "karate_club_get_info",
]

if _KARATE_CLUB_AVAILABLE:
    _logger.info("Karate Club adapter configured")
else:
    _logger.debug("Karate Club adapter not configured")
