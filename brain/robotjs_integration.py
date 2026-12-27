"""RobotJS integration for OKTIMAS.

RobotJS (unverified) [47] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/octalmage/robotjs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBOTJS_URL',)
_ROBOTJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBOTJS_ENDPOINT = _val
        break
_ROBOTJS_AVAILABLE = bool(_ROBOTJS_ENDPOINT)
_ROBOTJS_IMPORT_ERROR = None if _ROBOTJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RobotJS adapter"
)


_logger = logging.getLogger("oktimas.robotjs")


def is_robotjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBOTJS_AVAILABLE


def robotjs_memory_add(text: str, namespace: str = "robotjs") -> str:
    """Store a note in the OKTIMAS memory layer under the RobotJS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def robotjs_memory_search(query: str, namespace: str = "robotjs", k: int = 3) -> list:
    """Search OKTIMAS memory for RobotJS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def robotjs_get_info() -> dict:
    """Return RobotJS integration info for discovery/registry."""
    return {
        "name": "RobotJS",
        "repo": "https://github.com/octalmage/robotjs",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBOTJS_AVAILABLE,
        "load_error": _ROBOTJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_robotjs_available",
            "robotjs_memory_add",
            "robotjs_memory_search",
        ],
    }


__all__ = [
    "is_robotjs_available",
    "robotjs_memory_add",
    "robotjs_memory_search",
    "robotjs_get_info",
]

if _ROBOTJS_AVAILABLE:
    _logger.info("RobotJS adapter configured")
else:
    _logger.debug("RobotJS adapter not configured")
