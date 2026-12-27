"""Guidance integration for OKTIMAS.

Provides Guidance capabilities integrated into the OKTIMAS framework.
Guidance language for controlling LLMs

License: MIT (integrated as optional dependency)
Original: https://github.com/guidance-ai/guidance
"""

from __future__ import annotations

import logging
import os

# Guidance integration - only load if available
_GUIDANCE_AVAILABLE = False
_GUIDANCE_IMPORT_ERROR = None
try:
    import guidance
    _GUIDANCE_AVAILABLE = True
    _GUIDANCE_IMPORT_ERROR = None
except Exception as exc:
    _GUIDANCE_AVAILABLE = False
    _GUIDANCE_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.guidance")


def is_guidance_available() -> bool:
    """Check if Guidance is available in the current environment."""
    return _GUIDANCE_AVAILABLE


def guidance_memory_add(text: str, namespace: str = "guidance") -> str:
    """Add memory using Guidance namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def guidance_memory_search(query: str, namespace: str = "guidance", k: int = 3) -> list:
    """Search memory using Guidance query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def guidance_get_info() -> dict:
    """Return Guidance integration info for discovery/registry."""
    info = {
        "name": "Guidance",
        "repo": "https://github.com/guidance-ai/guidance",
        "license": "MIT",
        "available": _GUIDANCE_AVAILABLE,
        "load_error": _GUIDANCE_IMPORT_ERROR,
        "capabilities": [
            "is_guidance_available",
            "guidance_memory_add",
            "guidance_memory_search",
        ],
    }

    return info


__all__ = [
    "is_guidance_available",
    "guidance_memory_add",
    "guidance_memory_search",
    "guidance_get_info",
]

if _GUIDANCE_AVAILABLE:
    _logger.info("Guidance integration loaded successfully")
else:
    _logger.debug("Guidance not available - integration will be no-op")
