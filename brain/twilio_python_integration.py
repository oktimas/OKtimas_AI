"""Twilio Python integration for OKTIMAS.

Twilio Python (MIT) [1154] — optional Python package bridge with OKTIMAS memory.
https://github.com/twilio/twilio-python

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TWILIO_PYTHON_AVAILABLE = False
_TWILIO_PYTHON_IMPORT_ERROR = None
try:
    import twilio  # type: ignore
    _TWILIO_PYTHON_AVAILABLE = True
    _TWILIO_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _TWILIO_PYTHON_AVAILABLE = False
    _TWILIO_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.twilio_python")
_ENV_REQUIRED = ()


def is_twilio_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TWILIO_PYTHON_AVAILABLE


def twilio_python_memory_add(text: str, namespace: str = "twilio_python") -> str:
    """Store a note in the OKTIMAS memory layer under the Twilio Python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def twilio_python_memory_search(query: str, namespace: str = "twilio_python", k: int = 3) -> list:
    """Search OKTIMAS memory for Twilio Python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def twilio_python_get_info() -> dict:
    """Return Twilio Python integration info for discovery/registry."""
    info = {
        "name": "Twilio Python",
        "repo": "https://github.com/twilio/twilio-python",
        "license": "MIT",
        "package": "twilio",
        "available": _TWILIO_PYTHON_AVAILABLE,
        "load_error": _TWILIO_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_twilio_python_available",
            "twilio_python_memory_add",
            "twilio_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_twilio_python_available",
    "twilio_python_memory_add",
    "twilio_python_memory_search",
    "twilio_python_get_info",
]

if _TWILIO_PYTHON_AVAILABLE:
    _logger.info("Twilio Python integration loaded")
else:
    _logger.debug("Twilio Python not available - no-op bridge")
