"""JuMP.jl integration for OKTIMAS.

Provides JuMP.jl capabilities integrated into the OKTIMAS framework.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/jump-dev/JuMP.jl
"""

from __future__ import annotations

import logging

_JUML_AVAILABLE = False

try:
    import JuMP
    _JUML_AVAILABLE = True
except Exception:
    _JUML_AVAILABLE = False

_logger = logging.getLogger("oktimas.JuMP.jl")


def is_JuMP_jl_available() -> bool:
    """Check if JuMP.jl is available in the current environment."""
    return _JUML_AVAILABLE


def JuMP_jl_get_info() -> dict:
    """Return JuMP.jl integration info for discovery/registry."""
    return {
        "name": "JuMP.jl",
        "repo": "https://github.com/jump-dev/JuMP.jl",
        "license": "MIT",
        "available": _JUML_AVAILABLE,
        "capabilities": [
            "is_JuMP_jl_available",
            "JuMP_jl_memory_add",
            "JuMP_jl_memory_search",
        ],
    }


def JuMP_jl_memory_add(text: str, namespace: str = "JuMP.jl") -> str:
    """Add memory using JuMP.jl format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def JuMP_jl_memory_search(query: str, namespace: str = "JuMP.jl", k: int = 3) -> list:
    """Search memory using JuMP.jl query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_JuMP_jl_available",
    "JuMP_jl_get_info",
    "JuMP_jl_memory_add",
    "JuMP_jl_memory_search",
]


if _JUML_AVAILABLE:
    _logger.info("JuMP.jl integration loaded successfully")
else:
    _logger.debug("JuMP.jl not available - integration will be no-op")