"""LeRobot integration for OKTIMAS.

Robot learning datasets and policies.
https://github.com/huggingface/lerobot

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LEROBOT_AVAILABLE = False
_LEROBOT_IMPORT_ERROR = None
try:
    import lerobot  # type: ignore
    _LEROBOT_AVAILABLE = True
    _LEROBOT_IMPORT_ERROR = None
except Exception as exc:
    _LEROBOT_AVAILABLE = False
    _LEROBOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lerobot")
_ENV_REQUIRED = ()


def is_lerobot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LEROBOT_AVAILABLE


def lerobot_memory_add(text: str, namespace: str = "lerobot") -> str:
    """Store a note in the OKTIMAS memory layer under the LeRobot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lerobot_memory_search(query: str, namespace: str = "lerobot", k: int = 3) -> list:
    """Search OKTIMAS memory for LeRobot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lerobot_get_info() -> dict:
    """Return LeRobot integration info for discovery/registry."""
    info = {
        "name": "LeRobot",
        "repo": "https://github.com/huggingface/lerobot",
        "license": "Apache-2.0",
        "package": "lerobot",
        "available": _LEROBOT_AVAILABLE,
        "load_error": _LEROBOT_IMPORT_ERROR,
        "capabilities": [
            "is_lerobot_available",
            "lerobot_memory_add",
            "lerobot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lerobot_available",
    "lerobot_memory_add",
    "lerobot_memory_search",
    "lerobot_get_info",
]

if _LEROBOT_AVAILABLE:
    _logger.info("LeRobot integration loaded")
else:
    _logger.debug("LeRobot not available - no-op bridge")
