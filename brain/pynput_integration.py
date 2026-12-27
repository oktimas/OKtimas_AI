"""pynput integration for OKTIMAS.

pynput (LGPLv3) [43] — optional Python package bridge with OKTIMAS memory.
https://github.com/moses-palmer/pynput

License: LGPLv3. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYNPUT_AVAILABLE = False
_PYNPUT_IMPORT_ERROR = None
try:
    import pynput  # type: ignore
    _PYNPUT_AVAILABLE = True
    _PYNPUT_IMPORT_ERROR = None
except BaseException as exc:
    _PYNPUT_AVAILABLE = False
    _PYNPUT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pynput")
_ENV_REQUIRED = ('PYNPUT_URL',)


def is_pynput_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYNPUT_AVAILABLE


def pynput_memory_add(text: str, namespace: str = "pynput") -> str:
    """Store a note in the OKTIMAS memory layer under the pynput namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pynput_memory_search(query: str, namespace: str = "pynput", k: int = 3) -> list:
    """Search OKTIMAS memory for pynput notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pynput_get_info() -> dict:
    """Return pynput integration info for discovery/registry."""
    info = {
        "name": "pynput",
        "repo": "https://github.com/moses-palmer/pynput",
        "license": "LGPLv3",
        "package": "pynput",
        "available": _PYNPUT_AVAILABLE,
        "load_error": _PYNPUT_IMPORT_ERROR,
        "capabilities": [
            "is_pynput_available",
            "pynput_memory_add",
            "pynput_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pynput_available",
    "pynput_memory_add",
    "pynput_memory_search",
    "pynput_get_info",
]

if _PYNPUT_AVAILABLE:
    _logger.info("pynput integration loaded")
else:
    _logger.debug("pynput not available - no-op bridge")
