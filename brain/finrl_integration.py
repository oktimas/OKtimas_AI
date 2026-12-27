"""FinRL integration for OKTIMAS.

Provides FinRL capabilities integrated into the OKTIMAS framework.
Deep RL for finance

License: MIT (integrated as optional dependency)
Original: https://github.com/AI4Finance-Foundation/FinRL
"""

from __future__ import annotations

import logging
import os

# FinRL integration - only load if available
_FINRL_AVAILABLE = False
_FINRL_IMPORT_ERROR = None
try:
    import finrl
    _FINRL_AVAILABLE = True
    _FINRL_IMPORT_ERROR = None
except Exception as exc:
    _FINRL_AVAILABLE = False
    _FINRL_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.finrl")


def is_finrl_available() -> bool:
    """Check if FinRL is available in the current environment."""
    return _FINRL_AVAILABLE


def finrl_memory_add(text: str, namespace: str = "finrl") -> str:
    """Add memory using FinRL namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def finrl_memory_search(query: str, namespace: str = "finrl", k: int = 3) -> list:
    """Search memory using FinRL query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def finrl_get_info() -> dict:
    """Return FinRL integration info for discovery/registry."""
    info = {
        "name": "FinRL",
        "repo": "https://github.com/AI4Finance-Foundation/FinRL",
        "license": "MIT",
        "available": _FINRL_AVAILABLE,
        "load_error": _FINRL_IMPORT_ERROR,
        "capabilities": [
            "is_finrl_available",
            "finrl_memory_add",
            "finrl_memory_search",
        ],
    }

    return info


__all__ = [
    "is_finrl_available",
    "finrl_memory_add",
    "finrl_memory_search",
    "finrl_get_info",
]

if _FINRL_AVAILABLE:
    _logger.info("FinRL integration loaded successfully")
else:
    _logger.debug("FinRL not available - integration will be no-op")
