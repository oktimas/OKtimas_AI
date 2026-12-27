"""lingbot-map integration for OKTIMAS.

lingbot-map (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Robbyant/lingbot-map

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINGBOT_MAP_URL',)
_LINGBOT_MAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINGBOT_MAP_ENDPOINT = _val
        break
_LINGBOT_MAP_AVAILABLE = bool(_LINGBOT_MAP_ENDPOINT)
_LINGBOT_MAP_IMPORT_ERROR = None if _LINGBOT_MAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lingbot-map adapter"
)


_logger = logging.getLogger("oktimas.lingbot_map")


def is_lingbot_map_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINGBOT_MAP_AVAILABLE


def lingbot_map_memory_add(text: str, namespace: str = "lingbot_map") -> str:
    """Store a note in the OKTIMAS memory layer under the lingbot-map namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lingbot_map_memory_search(query: str, namespace: str = "lingbot_map", k: int = 3) -> list:
    """Search OKTIMAS memory for lingbot-map notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lingbot_map_get_info() -> dict:
    """Return lingbot-map integration info for discovery/registry."""
    return {
        "name": "lingbot-map",
        "repo": "https://github.com/Robbyant/lingbot-map",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINGBOT_MAP_AVAILABLE,
        "load_error": _LINGBOT_MAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lingbot_map_available",
            "lingbot_map_memory_add",
            "lingbot_map_memory_search",
        ],
    }


__all__ = [
    "is_lingbot_map_available",
    "lingbot_map_memory_add",
    "lingbot_map_memory_search",
    "lingbot_map_get_info",
]

if _LINGBOT_MAP_AVAILABLE:
    _logger.info("lingbot-map adapter configured")
else:
    _logger.debug("lingbot-map adapter not configured")
