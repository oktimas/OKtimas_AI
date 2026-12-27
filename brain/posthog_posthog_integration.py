"""posthog integration for OKTIMAS.

posthog (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/posthog/posthog

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POSTHOG_POSTHOG_URL',)
_POSTHOG_POSTHOG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POSTHOG_POSTHOG_ENDPOINT = _val
        break
_POSTHOG_POSTHOG_AVAILABLE = bool(_POSTHOG_POSTHOG_ENDPOINT)
_POSTHOG_POSTHOG_IMPORT_ERROR = None if _POSTHOG_POSTHOG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the posthog adapter"
)


_logger = logging.getLogger("oktimas.posthog_posthog")


def is_posthog_posthog_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POSTHOG_POSTHOG_AVAILABLE


def posthog_posthog_memory_add(text: str, namespace: str = "posthog_posthog") -> str:
    """Store a note in the OKTIMAS memory layer under the posthog namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def posthog_posthog_memory_search(query: str, namespace: str = "posthog_posthog", k: int = 3) -> list:
    """Search OKTIMAS memory for posthog notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def posthog_posthog_get_info() -> dict:
    """Return posthog integration info for discovery/registry."""
    return {
        "name": "posthog",
        "repo": "https://github.com/posthog/posthog",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _POSTHOG_POSTHOG_AVAILABLE,
        "load_error": _POSTHOG_POSTHOG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_posthog_posthog_available",
            "posthog_posthog_memory_add",
            "posthog_posthog_memory_search",
        ],
    }


__all__ = [
    "is_posthog_posthog_available",
    "posthog_posthog_memory_add",
    "posthog_posthog_memory_search",
    "posthog_posthog_get_info",
]

if _POSTHOG_POSTHOG_AVAILABLE:
    _logger.info("posthog adapter configured")
else:
    _logger.debug("posthog adapter not configured")
