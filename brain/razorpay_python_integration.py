"""razorpay-py integration for OKTIMAS.

razorpay-py (MIT) [1558] — optional Python package bridge with OKTIMAS memory.
https://github.com/razorpay/razorpay-python

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RAZORPAY_PYTHON_AVAILABLE = False
_RAZORPAY_PYTHON_IMPORT_ERROR = None
try:
    import razorpay  # type: ignore
    _RAZORPAY_PYTHON_AVAILABLE = True
    _RAZORPAY_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _RAZORPAY_PYTHON_AVAILABLE = False
    _RAZORPAY_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.razorpay_python")
_ENV_REQUIRED = ()


def is_razorpay_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RAZORPAY_PYTHON_AVAILABLE


def razorpay_python_memory_add(text: str, namespace: str = "razorpay_python") -> str:
    """Store a note in the OKTIMAS memory layer under the razorpay-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def razorpay_python_memory_search(query: str, namespace: str = "razorpay_python", k: int = 3) -> list:
    """Search OKTIMAS memory for razorpay-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def razorpay_python_get_info() -> dict:
    """Return razorpay-py integration info for discovery/registry."""
    info = {
        "name": "razorpay-py",
        "repo": "https://github.com/razorpay/razorpay-python",
        "license": "MIT",
        "package": "razorpay",
        "available": _RAZORPAY_PYTHON_AVAILABLE,
        "load_error": _RAZORPAY_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_razorpay_python_available",
            "razorpay_python_memory_add",
            "razorpay_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_razorpay_python_available",
    "razorpay_python_memory_add",
    "razorpay_python_memory_search",
    "razorpay_python_get_info",
]

if _RAZORPAY_PYTHON_AVAILABLE:
    _logger.info("razorpay-py integration loaded")
else:
    _logger.debug("razorpay-py not available - no-op bridge")
