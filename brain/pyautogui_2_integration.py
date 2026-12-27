"""PyAutoGUI integration for OKTIMAS.

PyAutoGUI (BSD) [42] — optional Python package bridge with OKTIMAS memory.
https://github.com/asweigart/pyautogui

License: BSD. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYAUTOGUI_2_AVAILABLE = False
_PYAUTOGUI_2_IMPORT_ERROR = None
try:
    import pyautogui  # type: ignore
    _PYAUTOGUI_2_AVAILABLE = True
    _PYAUTOGUI_2_IMPORT_ERROR = None
except BaseException as exc:
    _PYAUTOGUI_2_AVAILABLE = False
    _PYAUTOGUI_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyautogui_2")
_ENV_REQUIRED = ('PYAUTOGUI_2_URL',)


def is_pyautogui_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYAUTOGUI_2_AVAILABLE


def pyautogui_2_memory_add(text: str, namespace: str = "pyautogui_2") -> str:
    """Store a note in the OKTIMAS memory layer under the PyAutoGUI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyautogui_2_memory_search(query: str, namespace: str = "pyautogui_2", k: int = 3) -> list:
    """Search OKTIMAS memory for PyAutoGUI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyautogui_2_get_info() -> dict:
    """Return PyAutoGUI integration info for discovery/registry."""
    info = {
        "name": "PyAutoGUI",
        "repo": "https://github.com/asweigart/pyautogui",
        "license": "BSD",
        "package": "PyAutoGUI",
        "available": _PYAUTOGUI_2_AVAILABLE,
        "load_error": _PYAUTOGUI_2_IMPORT_ERROR,
        "capabilities": [
            "is_pyautogui_2_available",
            "pyautogui_2_memory_add",
            "pyautogui_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyautogui_2_available",
    "pyautogui_2_memory_add",
    "pyautogui_2_memory_search",
    "pyautogui_2_get_info",
]

if _PYAUTOGUI_2_AVAILABLE:
    _logger.info("PyAutoGUI integration loaded")
else:
    _logger.debug("PyAutoGUI not available - no-op bridge")
