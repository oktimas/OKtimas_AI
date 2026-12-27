"""BigCodeBench integration for OKTIMAS.

BigCodeBench (Apache-2.0) [B194] — optional Python package bridge with OKTIMAS memory.
https://github.com/bigcode-project/bigcodebench

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BIGCODEBENCH_AVAILABLE = False
_BIGCODEBENCH_IMPORT_ERROR = None
try:
    import bigcodebench  # type: ignore
    _BIGCODEBENCH_AVAILABLE = True
    _BIGCODEBENCH_IMPORT_ERROR = None
except Exception as exc:
    _BIGCODEBENCH_AVAILABLE = False
    _BIGCODEBENCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.bigcodebench")
_ENV_REQUIRED = ()


def is_bigcodebench_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BIGCODEBENCH_AVAILABLE


def bigcodebench_memory_add(text: str, namespace: str = "bigcodebench") -> str:
    """Store a note in the OKTIMAS memory layer under the BigCodeBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bigcodebench_memory_search(query: str, namespace: str = "bigcodebench", k: int = 3) -> list:
    """Search OKTIMAS memory for BigCodeBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bigcodebench_get_info() -> dict:
    """Return BigCodeBench integration info for discovery/registry."""
    info = {
        "name": "BigCodeBench",
        "repo": "https://github.com/bigcode-project/bigcodebench",
        "license": "Apache-2.0",
        "package": "bigcodebench",
        "available": _BIGCODEBENCH_AVAILABLE,
        "load_error": _BIGCODEBENCH_IMPORT_ERROR,
        "capabilities": [
            "is_bigcodebench_available",
            "bigcodebench_memory_add",
            "bigcodebench_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_bigcodebench_available",
    "bigcodebench_memory_add",
    "bigcodebench_memory_search",
    "bigcodebench_get_info",
]

if _BIGCODEBENCH_AVAILABLE:
    _logger.info("BigCodeBench integration loaded")
else:
    _logger.debug("BigCodeBench not available - no-op bridge")
