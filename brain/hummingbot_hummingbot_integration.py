"""hummingbot integration for OKTIMAS.

hummingbot (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hummingbot/hummingbot

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUMMINGBOT_HUMMINGBOT_URL',)
_HUMMINGBOT_HUMMINGBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUMMINGBOT_HUMMINGBOT_ENDPOINT = _val
        break
_HUMMINGBOT_HUMMINGBOT_AVAILABLE = bool(_HUMMINGBOT_HUMMINGBOT_ENDPOINT)
_HUMMINGBOT_HUMMINGBOT_IMPORT_ERROR = None if _HUMMINGBOT_HUMMINGBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hummingbot adapter"
)


_logger = logging.getLogger("oktimas.hummingbot_hummingbot")


def is_hummingbot_hummingbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUMMINGBOT_HUMMINGBOT_AVAILABLE


def hummingbot_hummingbot_memory_add(text: str, namespace: str = "hummingbot_hummingbot") -> str:
    """Store a note in the OKTIMAS memory layer under the hummingbot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hummingbot_hummingbot_memory_search(query: str, namespace: str = "hummingbot_hummingbot", k: int = 3) -> list:
    """Search OKTIMAS memory for hummingbot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hummingbot_hummingbot_get_info() -> dict:
    """Return hummingbot integration info for discovery/registry."""
    return {
        "name": "hummingbot",
        "repo": "https://github.com/hummingbot/hummingbot",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HUMMINGBOT_HUMMINGBOT_AVAILABLE,
        "load_error": _HUMMINGBOT_HUMMINGBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hummingbot_hummingbot_available",
            "hummingbot_hummingbot_memory_add",
            "hummingbot_hummingbot_memory_search",
        ],
    }


__all__ = [
    "is_hummingbot_hummingbot_available",
    "hummingbot_hummingbot_memory_add",
    "hummingbot_hummingbot_memory_search",
    "hummingbot_hummingbot_get_info",
]

if _HUMMINGBOT_HUMMINGBOT_AVAILABLE:
    _logger.info("hummingbot adapter configured")
else:
    _logger.debug("hummingbot adapter not configured")
