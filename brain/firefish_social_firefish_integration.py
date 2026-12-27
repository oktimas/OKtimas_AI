"""firefish-social/firefish integration for OKTIMAS.

firefish-social/firefish (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firefish-social/firefish

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIREFISH_SOCIAL_FIREFISH_URL',)
_FIREFISH_SOCIAL_FIREFISH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIREFISH_SOCIAL_FIREFISH_ENDPOINT = _val
        break
_FIREFISH_SOCIAL_FIREFISH_AVAILABLE = bool(_FIREFISH_SOCIAL_FIREFISH_ENDPOINT)
_FIREFISH_SOCIAL_FIREFISH_IMPORT_ERROR = None if _FIREFISH_SOCIAL_FIREFISH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firefish-social/firefish adapter"
)


_logger = logging.getLogger("oktimas.firefish_social_firefish")


def is_firefish_social_firefish_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIREFISH_SOCIAL_FIREFISH_AVAILABLE


def firefish_social_firefish_memory_add(text: str, namespace: str = "firefish_social_firefish") -> str:
    """Store a note in the OKTIMAS memory layer under the firefish-social/firefish namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firefish_social_firefish_memory_search(query: str, namespace: str = "firefish_social_firefish", k: int = 3) -> list:
    """Search OKTIMAS memory for firefish-social/firefish notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firefish_social_firefish_get_info() -> dict:
    """Return firefish-social/firefish integration info for discovery/registry."""
    return {
        "name": "firefish-social/firefish",
        "repo": "https://github.com/firefish-social/firefish",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIREFISH_SOCIAL_FIREFISH_AVAILABLE,
        "load_error": _FIREFISH_SOCIAL_FIREFISH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firefish_social_firefish_available",
            "firefish_social_firefish_memory_add",
            "firefish_social_firefish_memory_search",
        ],
    }


__all__ = [
    "is_firefish_social_firefish_available",
    "firefish_social_firefish_memory_add",
    "firefish_social_firefish_memory_search",
    "firefish_social_firefish_get_info",
]

if _FIREFISH_SOCIAL_FIREFISH_AVAILABLE:
    _logger.info("firefish-social/firefish adapter configured")
else:
    _logger.debug("firefish-social/firefish adapter not configured")
