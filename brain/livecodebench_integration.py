"""LiveCodeBench integration for OKTIMAS.

LiveCodeBench (Apache-2.0) [B195] — optional Python package bridge with OKTIMAS memory.
https://github.com/LiveCodeBench/LiveCodeBench

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LIVECODEBENCH_AVAILABLE = False
_LIVECODEBENCH_IMPORT_ERROR = None
try:
    import livecodebench  # type: ignore
    _LIVECODEBENCH_AVAILABLE = True
    _LIVECODEBENCH_IMPORT_ERROR = None
except Exception as exc:
    _LIVECODEBENCH_AVAILABLE = False
    _LIVECODEBENCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.livecodebench")
_ENV_REQUIRED = ()


def is_livecodebench_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LIVECODEBENCH_AVAILABLE


def livecodebench_memory_add(text: str, namespace: str = "livecodebench") -> str:
    """Store a note in the OKTIMAS memory layer under the LiveCodeBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def livecodebench_memory_search(query: str, namespace: str = "livecodebench", k: int = 3) -> list:
    """Search OKTIMAS memory for LiveCodeBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def livecodebench_get_info() -> dict:
    """Return LiveCodeBench integration info for discovery/registry."""
    info = {
        "name": "LiveCodeBench",
        "repo": "https://github.com/LiveCodeBench/LiveCodeBench",
        "license": "Apache-2.0",
        "package": "livecodebench",
        "available": _LIVECODEBENCH_AVAILABLE,
        "load_error": _LIVECODEBENCH_IMPORT_ERROR,
        "capabilities": [
            "is_livecodebench_available",
            "livecodebench_memory_add",
            "livecodebench_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_livecodebench_available",
    "livecodebench_memory_add",
    "livecodebench_memory_search",
    "livecodebench_get_info",
]

if _LIVECODEBENCH_AVAILABLE:
    _logger.info("LiveCodeBench integration loaded")
else:
    _logger.debug("LiveCodeBench not available - no-op bridge")
