"""ONEARMY/community-platform integration for OKTIMAS.

ONEARMY/community-platform (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ONEARMY/community-platform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ONEARMY_COMMUNITY_PLATFORM_URL',)
_ONEARMY_COMMUNITY_PLATFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ONEARMY_COMMUNITY_PLATFORM_ENDPOINT = _val
        break
_ONEARMY_COMMUNITY_PLATFORM_AVAILABLE = bool(_ONEARMY_COMMUNITY_PLATFORM_ENDPOINT)
_ONEARMY_COMMUNITY_PLATFORM_IMPORT_ERROR = None if _ONEARMY_COMMUNITY_PLATFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ONEARMY/community-platform adapter"
)


_logger = logging.getLogger("oktimas.onearmy_community_platform")


def is_onearmy_community_platform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ONEARMY_COMMUNITY_PLATFORM_AVAILABLE


def onearmy_community_platform_memory_add(text: str, namespace: str = "onearmy_community_platform") -> str:
    """Store a note in the OKTIMAS memory layer under the ONEARMY/community-platform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def onearmy_community_platform_memory_search(query: str, namespace: str = "onearmy_community_platform", k: int = 3) -> list:
    """Search OKTIMAS memory for ONEARMY/community-platform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def onearmy_community_platform_get_info() -> dict:
    """Return ONEARMY/community-platform integration info for discovery/registry."""
    return {
        "name": "ONEARMY/community-platform",
        "repo": "https://github.com/ONEARMY/community-platform",
        "license": "unverified",
        "kind": "adapter",
        "available": _ONEARMY_COMMUNITY_PLATFORM_AVAILABLE,
        "load_error": _ONEARMY_COMMUNITY_PLATFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_onearmy_community_platform_available",
            "onearmy_community_platform_memory_add",
            "onearmy_community_platform_memory_search",
        ],
    }


__all__ = [
    "is_onearmy_community_platform_available",
    "onearmy_community_platform_memory_add",
    "onearmy_community_platform_memory_search",
    "onearmy_community_platform_get_info",
]

if _ONEARMY_COMMUNITY_PLATFORM_AVAILABLE:
    _logger.info("ONEARMY/community-platform adapter configured")
else:
    _logger.debug("ONEARMY/community-platform adapter not configured")
