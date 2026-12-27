"""jailbreakbench integration for OKTIMAS.

jailbreakbench (MIT License) [1492] — optional Python package bridge with OKTIMAS memory.
https://github.com/JailbreakBench/jailbreakbench

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JAILBREAKBENCH_2_AVAILABLE = False
_JAILBREAKBENCH_2_IMPORT_ERROR = None
try:
    import jailbreakbench  # type: ignore
    _JAILBREAKBENCH_2_AVAILABLE = True
    _JAILBREAKBENCH_2_IMPORT_ERROR = None
except BaseException as exc:
    _JAILBREAKBENCH_2_AVAILABLE = False
    _JAILBREAKBENCH_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.jailbreakbench_2")
_ENV_REQUIRED = ()


def is_jailbreakbench_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JAILBREAKBENCH_2_AVAILABLE


def jailbreakbench_2_memory_add(text: str, namespace: str = "jailbreakbench_2") -> str:
    """Store a note in the OKTIMAS memory layer under the jailbreakbench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jailbreakbench_2_memory_search(query: str, namespace: str = "jailbreakbench_2", k: int = 3) -> list:
    """Search OKTIMAS memory for jailbreakbench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jailbreakbench_2_get_info() -> dict:
    """Return jailbreakbench integration info for discovery/registry."""
    info = {
        "name": "jailbreakbench",
        "repo": "https://github.com/JailbreakBench/jailbreakbench",
        "license": "MIT License",
        "package": "jailbreakbench",
        "available": _JAILBREAKBENCH_2_AVAILABLE,
        "load_error": _JAILBREAKBENCH_2_IMPORT_ERROR,
        "capabilities": [
            "is_jailbreakbench_2_available",
            "jailbreakbench_2_memory_add",
            "jailbreakbench_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_jailbreakbench_2_available",
    "jailbreakbench_2_memory_add",
    "jailbreakbench_2_memory_search",
    "jailbreakbench_2_get_info",
]

if _JAILBREAKBENCH_2_AVAILABLE:
    _logger.info("jailbreakbench integration loaded")
else:
    _logger.debug("jailbreakbench not available - no-op bridge")
