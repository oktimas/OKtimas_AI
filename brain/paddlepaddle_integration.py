"""PaddlePaddle integration for OKTIMAS.

PaddlePaddle (Apache Software License) [177] — optional Python package bridge with OKTIMAS memory.
https://github.com/PaddlePaddle/Paddle

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PADDLEPADDLE_AVAILABLE = False
_PADDLEPADDLE_IMPORT_ERROR = None
try:
    import paddle  # type: ignore  # pip package: paddlepaddle
    _PADDLEPADDLE_AVAILABLE = True
    _PADDLEPADDLE_IMPORT_ERROR = None
except BaseException as exc:
    _PADDLEPADDLE_AVAILABLE = False
    _PADDLEPADDLE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.paddlepaddle")
_ENV_REQUIRED = ('PADDLEPADDLE_URL',)


def is_paddlepaddle_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PADDLEPADDLE_AVAILABLE


def paddlepaddle_memory_add(text: str, namespace: str = "paddlepaddle") -> str:
    """Store a note in the OKTIMAS memory layer under the PaddlePaddle namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paddlepaddle_memory_search(query: str, namespace: str = "paddlepaddle", k: int = 3) -> list:
    """Search OKTIMAS memory for PaddlePaddle notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paddlepaddle_get_info() -> dict:
    """Return PaddlePaddle integration info for discovery/registry."""
    info = {
        "name": "PaddlePaddle",
        "repo": "https://github.com/PaddlePaddle/Paddle",
        "license": "Apache Software License",
        "package": "paddlepaddle",
        "available": _PADDLEPADDLE_AVAILABLE,
        "load_error": _PADDLEPADDLE_IMPORT_ERROR,
        "capabilities": [
            "is_paddlepaddle_available",
            "paddlepaddle_memory_add",
            "paddlepaddle_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_paddlepaddle_available",
    "paddlepaddle_memory_add",
    "paddlepaddle_memory_search",
    "paddlepaddle_get_info",
]

if _PADDLEPADDLE_AVAILABLE:
    _logger.info("PaddlePaddle integration loaded")
else:
    _logger.debug("PaddlePaddle not available - no-op bridge")
