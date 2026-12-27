"""TensorFlow integration for OKTIMAS.

TensorFlow (Apache-2.0) [B172] — optional Python package bridge with OKTIMAS memory.
https://github.com/tensorflow/tensorflow

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TENSORFLOW_AVAILABLE = False
_TENSORFLOW_IMPORT_ERROR = None
try:
    import tensorflow  # type: ignore
    _TENSORFLOW_AVAILABLE = True
    _TENSORFLOW_IMPORT_ERROR = None
except Exception as exc:
    _TENSORFLOW_AVAILABLE = False
    _TENSORFLOW_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tensorflow")
_ENV_REQUIRED = ()


def is_tensorflow_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TENSORFLOW_AVAILABLE


def tensorflow_memory_add(text: str, namespace: str = "tensorflow") -> str:
    """Store a note in the OKTIMAS memory layer under the TensorFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tensorflow_memory_search(query: str, namespace: str = "tensorflow", k: int = 3) -> list:
    """Search OKTIMAS memory for TensorFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tensorflow_get_info() -> dict:
    """Return TensorFlow integration info for discovery/registry."""
    info = {
        "name": "TensorFlow",
        "repo": "https://github.com/tensorflow/tensorflow",
        "license": "Apache-2.0",
        "package": "tensorflow",
        "available": _TENSORFLOW_AVAILABLE,
        "load_error": _TENSORFLOW_IMPORT_ERROR,
        "capabilities": [
            "is_tensorflow_available",
            "tensorflow_memory_add",
            "tensorflow_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tensorflow_available",
    "tensorflow_memory_add",
    "tensorflow_memory_search",
    "tensorflow_get_info",
]

if _TENSORFLOW_AVAILABLE:
    _logger.info("TensorFlow integration loaded")
else:
    _logger.debug("TensorFlow not available - no-op bridge")
