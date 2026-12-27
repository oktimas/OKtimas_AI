"""JailbreakBench integration for OKTIMAS.

JailbreakBench (MIT) [B216] — optional Python package bridge with OKTIMAS memory.
https://github.com/JailbreakBench/jailbreakbench

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JAILBREAKBENCH_AVAILABLE = False
_JAILBREAKBENCH_IMPORT_ERROR = None
try:
    import jailbreakbench  # type: ignore
    _JAILBREAKBENCH_AVAILABLE = True
    _JAILBREAKBENCH_IMPORT_ERROR = None
except Exception as exc:
    _JAILBREAKBENCH_AVAILABLE = False
    _JAILBREAKBENCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.jailbreakbench")
_ENV_REQUIRED = ()


def is_jailbreakbench_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JAILBREAKBENCH_AVAILABLE


def jailbreakbench_memory_add(text: str, namespace: str = "jailbreakbench") -> str:
    """Store a note in the OKTIMAS memory layer under the JailbreakBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jailbreakbench_memory_search(query: str, namespace: str = "jailbreakbench", k: int = 3) -> list:
    """Search OKTIMAS memory for JailbreakBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jailbreakbench_get_info() -> dict:
    """Return JailbreakBench integration info for discovery/registry."""
    info = {
        "name": "JailbreakBench",
        "repo": "https://github.com/JailbreakBench/jailbreakbench",
        "license": "MIT",
        "package": "jailbreakbench",
        "available": _JAILBREAKBENCH_AVAILABLE,
        "load_error": _JAILBREAKBENCH_IMPORT_ERROR,
        "capabilities": [
            "is_jailbreakbench_available",
            "jailbreakbench_memory_add",
            "jailbreakbench_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_jailbreakbench_available",
    "jailbreakbench_memory_add",
    "jailbreakbench_memory_search",
    "jailbreakbench_get_info",
]

if _JAILBREAKBENCH_AVAILABLE:
    _logger.info("JailbreakBench integration loaded")
else:
    _logger.debug("JailbreakBench not available - no-op bridge")
