"""autoclip integration for OKTIMAS.

autoclip (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zhouxiaoka/autoclip

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOCLIP_URL',)
_AUTOCLIP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOCLIP_ENDPOINT = _val
        break
_AUTOCLIP_AVAILABLE = bool(_AUTOCLIP_ENDPOINT)
_AUTOCLIP_IMPORT_ERROR = None if _AUTOCLIP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the autoclip adapter"
)


_logger = logging.getLogger("oktimas.autoclip")


def is_autoclip_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOCLIP_AVAILABLE


def autoclip_memory_add(text: str, namespace: str = "autoclip") -> str:
    """Store a note in the OKTIMAS memory layer under the autoclip namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autoclip_memory_search(query: str, namespace: str = "autoclip", k: int = 3) -> list:
    """Search OKTIMAS memory for autoclip notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autoclip_get_info() -> dict:
    """Return autoclip integration info for discovery/registry."""
    return {
        "name": "autoclip",
        "repo": "https://github.com/zhouxiaoka/autoclip",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOCLIP_AVAILABLE,
        "load_error": _AUTOCLIP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autoclip_available",
            "autoclip_memory_add",
            "autoclip_memory_search",
        ],
    }


__all__ = [
    "is_autoclip_available",
    "autoclip_memory_add",
    "autoclip_memory_search",
    "autoclip_get_info",
]

if _AUTOCLIP_AVAILABLE:
    _logger.info("autoclip adapter configured")
else:
    _logger.debug("autoclip adapter not configured")
