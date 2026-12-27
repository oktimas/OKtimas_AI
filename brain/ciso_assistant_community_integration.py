"""ciso-assistant integration for OKTIMAS.

ciso-assistant (unverified) [1586] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/intuitem/ciso-assistant-community

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CISO_ASSISTANT_COMMUNITY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CISO_ASSISTANT_COMMUNITY_ENDPOINT = _val
        break
_CISO_ASSISTANT_COMMUNITY_AVAILABLE = bool(_CISO_ASSISTANT_COMMUNITY_ENDPOINT)
_CISO_ASSISTANT_COMMUNITY_IMPORT_ERROR = None if _CISO_ASSISTANT_COMMUNITY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ciso-assistant adapter"
)


_logger = logging.getLogger("oktimas.ciso_assistant_community")


def is_ciso_assistant_community_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CISO_ASSISTANT_COMMUNITY_AVAILABLE


def ciso_assistant_community_memory_add(text: str, namespace: str = "ciso_assistant_community") -> str:
    """Store a note in the OKTIMAS memory layer under the ciso-assistant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ciso_assistant_community_memory_search(query: str, namespace: str = "ciso_assistant_community", k: int = 3) -> list:
    """Search OKTIMAS memory for ciso-assistant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ciso_assistant_community_get_info() -> dict:
    """Return ciso-assistant integration info for discovery/registry."""
    return {
        "name": "ciso-assistant",
        "repo": "https://github.com/intuitem/ciso-assistant-community",
        "license": "unverified",
        "kind": "adapter",
        "available": _CISO_ASSISTANT_COMMUNITY_AVAILABLE,
        "load_error": _CISO_ASSISTANT_COMMUNITY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ciso_assistant_community_available",
            "ciso_assistant_community_memory_add",
            "ciso_assistant_community_memory_search",
        ],
    }


__all__ = [
    "is_ciso_assistant_community_available",
    "ciso_assistant_community_memory_add",
    "ciso_assistant_community_memory_search",
    "ciso_assistant_community_get_info",
]

if _CISO_ASSISTANT_COMMUNITY_AVAILABLE:
    _logger.info("ciso-assistant adapter configured")
else:
    _logger.debug("ciso-assistant adapter not configured")
