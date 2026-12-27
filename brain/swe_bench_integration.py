"""swe-bench integration for OKTIMAS.

swe-bench (MIT License) [1519] — optional Python package bridge with OKTIMAS memory.
https://github.com/SWE-bench/SWE-bench

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SWE_BENCH_AVAILABLE = False
_SWE_BENCH_IMPORT_ERROR = None
try:
    import swebench  # type: ignore
    _SWE_BENCH_AVAILABLE = True
    _SWE_BENCH_IMPORT_ERROR = None
except BaseException as exc:
    _SWE_BENCH_AVAILABLE = False
    _SWE_BENCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.swe_bench")
_ENV_REQUIRED = ()


def is_swe_bench_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SWE_BENCH_AVAILABLE


def swe_bench_memory_add(text: str, namespace: str = "swe_bench") -> str:
    """Store a note in the OKTIMAS memory layer under the swe-bench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swe_bench_memory_search(query: str, namespace: str = "swe_bench", k: int = 3) -> list:
    """Search OKTIMAS memory for swe-bench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def swe_bench_get_info() -> dict:
    """Return swe-bench integration info for discovery/registry."""
    info = {
        "name": "swe-bench",
        "repo": "https://github.com/SWE-bench/SWE-bench",
        "license": "MIT License",
        "package": "swebench",
        "available": _SWE_BENCH_AVAILABLE,
        "load_error": _SWE_BENCH_IMPORT_ERROR,
        "capabilities": [
            "is_swe_bench_available",
            "swe_bench_memory_add",
            "swe_bench_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_swe_bench_available",
    "swe_bench_memory_add",
    "swe_bench_memory_search",
    "swe_bench_get_info",
]

if _SWE_BENCH_AVAILABLE:
    _logger.info("swe-bench integration loaded")
else:
    _logger.debug("swe-bench not available - no-op bridge")
