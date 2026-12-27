"""hertzbeat integration for OKTIMAS.

hertzbeat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/hertzbeat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HERTZBEAT_URL',)
_HERTZBEAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HERTZBEAT_ENDPOINT = _val
        break
_HERTZBEAT_AVAILABLE = bool(_HERTZBEAT_ENDPOINT)
_HERTZBEAT_IMPORT_ERROR = None if _HERTZBEAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hertzbeat adapter"
)


_logger = logging.getLogger("oktimas.hertzbeat")


def is_hertzbeat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HERTZBEAT_AVAILABLE


def hertzbeat_memory_add(text: str, namespace: str = "hertzbeat") -> str:
    """Store a note in the OKTIMAS memory layer under the hertzbeat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hertzbeat_memory_search(query: str, namespace: str = "hertzbeat", k: int = 3) -> list:
    """Search OKTIMAS memory for hertzbeat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hertzbeat_get_info() -> dict:
    """Return hertzbeat integration info for discovery/registry."""
    return {
        "name": "hertzbeat",
        "repo": "https://github.com/apache/hertzbeat",
        "license": "unverified",
        "kind": "adapter",
        "available": _HERTZBEAT_AVAILABLE,
        "load_error": _HERTZBEAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hertzbeat_available",
            "hertzbeat_memory_add",
            "hertzbeat_memory_search",
        ],
    }


__all__ = [
    "is_hertzbeat_available",
    "hertzbeat_memory_add",
    "hertzbeat_memory_search",
    "hertzbeat_get_info",
]

if _HERTZBEAT_AVAILABLE:
    _logger.info("hertzbeat adapter configured")
else:
    _logger.debug("hertzbeat adapter not configured")
