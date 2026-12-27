"""UVdesk integration for OKTIMAS.

UVdesk (unverified) [687] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/uvdesk/community-skeleton

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COMMUNITY_SKELETON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMMUNITY_SKELETON_ENDPOINT = _val
        break
_COMMUNITY_SKELETON_AVAILABLE = bool(_COMMUNITY_SKELETON_ENDPOINT)
_COMMUNITY_SKELETON_IMPORT_ERROR = None if _COMMUNITY_SKELETON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UVdesk adapter"
)


_logger = logging.getLogger("oktimas.community_skeleton")


def is_community_skeleton_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMMUNITY_SKELETON_AVAILABLE


def community_skeleton_memory_add(text: str, namespace: str = "community_skeleton") -> str:
    """Store a note in the OKTIMAS memory layer under the UVdesk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def community_skeleton_memory_search(query: str, namespace: str = "community_skeleton", k: int = 3) -> list:
    """Search OKTIMAS memory for UVdesk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def community_skeleton_get_info() -> dict:
    """Return UVdesk integration info for discovery/registry."""
    return {
        "name": "UVdesk",
        "repo": "https://github.com/uvdesk/community-skeleton",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMMUNITY_SKELETON_AVAILABLE,
        "load_error": _COMMUNITY_SKELETON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_community_skeleton_available",
            "community_skeleton_memory_add",
            "community_skeleton_memory_search",
        ],
    }


__all__ = [
    "is_community_skeleton_available",
    "community_skeleton_memory_add",
    "community_skeleton_memory_search",
    "community_skeleton_get_info",
]

if _COMMUNITY_SKELETON_AVAILABLE:
    _logger.info("UVdesk adapter configured")
else:
    _logger.debug("UVdesk adapter not configured")
