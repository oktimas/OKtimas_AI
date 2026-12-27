"""tau-bench integration for OKTIMAS.

Provides tau-bench capabilities integrated into the OKTIMAS framework.
Benchmark for tool-agent-user interaction

License: MIT (integrated as optional dependency)
Original: https://github.com/sierra-research/tau-bench
"""

from __future__ import annotations

import logging
import os

# tau-bench integration - only load if available
_TAU_BENCH_AVAILABLE = False
_TAU_BENCH_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_TAU_BENCH_AVAILABLE = False
_TAU_BENCH_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.tau_bench")


def is_tau_bench_available() -> bool:
    """Check if tau-bench is available in the current environment."""
    return _TAU_BENCH_AVAILABLE


def tau_bench_memory_add(text: str, namespace: str = "tau_bench") -> str:
    """Add memory using tau-bench namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tau_bench_memory_search(query: str, namespace: str = "tau_bench", k: int = 3) -> list:
    """Search memory using tau-bench query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tau_bench_get_info() -> dict:
    """Return tau-bench integration info for discovery/registry."""
    info = {
        "name": "tau-bench",
        "repo": "https://github.com/sierra-research/tau-bench",
        "license": "MIT",
        "available": _TAU_BENCH_AVAILABLE,
        "load_error": _TAU_BENCH_IMPORT_ERROR,
        "capabilities": [
            "is_tau_bench_available",
            "tau_bench_memory_add",
            "tau_bench_memory_search",
        ],
    }

    return info


__all__ = [
    "is_tau_bench_available",
    "tau_bench_memory_add",
    "tau_bench_memory_search",
    "tau_bench_get_info",
]

if _TAU_BENCH_AVAILABLE:
    _logger.info("tau-bench integration loaded successfully")
else:
    _logger.debug("tau-bench not available - integration will be no-op")
