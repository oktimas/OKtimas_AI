"""HomeRobot integration for OKTIMAS.

HomeRobot (unverified) [548] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/home-robot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOMEROBOT_URL',)
_HOMEROBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOMEROBOT_ENDPOINT = _val
        break
_HOMEROBOT_AVAILABLE = bool(_HOMEROBOT_ENDPOINT)
_HOMEROBOT_IMPORT_ERROR = None if _HOMEROBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HomeRobot adapter"
)


_logger = logging.getLogger("oktimas.homerobot")


def is_homerobot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOMEROBOT_AVAILABLE


def homerobot_memory_add(text: str, namespace: str = "homerobot") -> str:
    """Store a note in the OKTIMAS memory layer under the HomeRobot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def homerobot_memory_search(query: str, namespace: str = "homerobot", k: int = 3) -> list:
    """Search OKTIMAS memory for HomeRobot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def homerobot_get_info() -> dict:
    """Return HomeRobot integration info for discovery/registry."""
    return {
        "name": "HomeRobot",
        "repo": "https://github.com/facebookresearch/home-robot",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOMEROBOT_AVAILABLE,
        "load_error": _HOMEROBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_homerobot_available",
            "homerobot_memory_add",
            "homerobot_memory_search",
        ],
    }


__all__ = [
    "is_homerobot_available",
    "homerobot_memory_add",
    "homerobot_memory_search",
    "homerobot_get_info",
]

if _HOMEROBOT_AVAILABLE:
    _logger.info("HomeRobot adapter configured")
else:
    _logger.debug("HomeRobot adapter not configured")
