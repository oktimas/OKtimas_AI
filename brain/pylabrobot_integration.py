"""PyLabRobot integration for OKTIMAS.

PyLabRobot (MIT) [1025] — optional Python package bridge with OKTIMAS memory.
https://github.com/PyLabRobot/pylabrobot

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYLABROBOT_AVAILABLE = False
_PYLABROBOT_IMPORT_ERROR = None
try:
    import pylabrobot  # type: ignore
    _PYLABROBOT_AVAILABLE = True
    _PYLABROBOT_IMPORT_ERROR = None
except BaseException as exc:
    _PYLABROBOT_AVAILABLE = False
    _PYLABROBOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pylabrobot")
_ENV_REQUIRED = ()


def is_pylabrobot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYLABROBOT_AVAILABLE


def pylabrobot_memory_add(text: str, namespace: str = "pylabrobot") -> str:
    """Store a note in the OKTIMAS memory layer under the PyLabRobot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pylabrobot_memory_search(query: str, namespace: str = "pylabrobot", k: int = 3) -> list:
    """Search OKTIMAS memory for PyLabRobot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pylabrobot_get_info() -> dict:
    """Return PyLabRobot integration info for discovery/registry."""
    info = {
        "name": "PyLabRobot",
        "repo": "https://github.com/PyLabRobot/pylabrobot",
        "license": "MIT",
        "package": "pylabrobot",
        "available": _PYLABROBOT_AVAILABLE,
        "load_error": _PYLABROBOT_IMPORT_ERROR,
        "capabilities": [
            "is_pylabrobot_available",
            "pylabrobot_memory_add",
            "pylabrobot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pylabrobot_available",
    "pylabrobot_memory_add",
    "pylabrobot_memory_search",
    "pylabrobot_get_info",
]

if _PYLABROBOT_AVAILABLE:
    _logger.info("PyLabRobot integration loaded")
else:
    _logger.debug("PyLabRobot not available - no-op bridge")
