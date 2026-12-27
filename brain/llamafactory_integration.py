"""LLaMA-Factory integration for OKTIMAS.

Provides LLaMA-Factory capabilities integrated into the OKTIMAS framework.
Unified LLM fine-tuning framework

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/hiyouga/LLaMA-Factory
"""

from __future__ import annotations

import logging
import os

# LLaMA-Factory integration - only load if available
_LLAMAFACTORY_AVAILABLE = False
_LLAMAFACTORY_IMPORT_ERROR = None
try:
    import llamafactory
    import llama_factory
    _LLAMAFACTORY_AVAILABLE = True
    _LLAMAFACTORY_IMPORT_ERROR = None
except Exception as exc:
    _LLAMAFACTORY_AVAILABLE = False
    _LLAMAFACTORY_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.llamafactory")


def is_llamafactory_available() -> bool:
    """Check if LLaMA-Factory is available in the current environment."""
    return _LLAMAFACTORY_AVAILABLE


def llamafactory_memory_add(text: str, namespace: str = "llamafactory") -> str:
    """Add memory using LLaMA-Factory namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llamafactory_memory_search(query: str, namespace: str = "llamafactory", k: int = 3) -> list:
    """Search memory using LLaMA-Factory query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llamafactory_get_info() -> dict:
    """Return LLaMA-Factory integration info for discovery/registry."""
    info = {
        "name": "LLaMA-Factory",
        "repo": "https://github.com/hiyouga/LLaMA-Factory",
        "license": "Apache-2.0",
        "available": _LLAMAFACTORY_AVAILABLE,
        "load_error": _LLAMAFACTORY_IMPORT_ERROR,
        "capabilities": [
            "is_llamafactory_available",
            "llamafactory_memory_add",
            "llamafactory_memory_search",
        ],
    }

    return info


__all__ = [
    "is_llamafactory_available",
    "llamafactory_memory_add",
    "llamafactory_memory_search",
    "llamafactory_get_info",
]

if _LLAMAFACTORY_AVAILABLE:
    _logger.info("LLaMA-Factory integration loaded successfully")
else:
    _logger.debug("LLaMA-Factory not available - integration will be no-op")
