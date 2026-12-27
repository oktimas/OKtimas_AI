"""
Vercel AI SDK integration for OKTIMAS.

Provides select Vercel AI SDK capabilities integrated into the OKTIMAS framework.
Vercel AI SDK is a full-stack AI SDK for building AI-powered user interfaces
with multi-model support.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
Original: https://github.com/vercel/ai
"""

from __future__ import annotations

import logging

# Vercel AI SDK integration - only load if available
_VERCEL_AI_AVAILABLE = False

try:
    import ai  # ai (Vercel AI SDK core)
    _VERCEL_AI_AVAILABLE = True
except Exception:
    _VERCEL_AI_AVAILABLE = False
_logger = logging.getLogger("oktimas.vercel_ai")


def is_vercel_ai_available() -> bool:
    """Check if Vercel AI SDK is available in the current environment."""
    if not _VERCEL_AI_AVAILABLE:
        _logger.warning("Vercel AI SDK not available. Install with: npm install ai")
    return _VERCEL_AI_AVAILABLE


def _check_available() -> bool:
    """Check if Vercel AI SDK is available."""
    return is_vercel_ai_available()


def vercel_ai_get_info() -> dict:
    """Return Vercel AI SDK integration info for discovery/registry."""
    return {
        "name": "Vercel AI SDK",
        "repo": "https://github.com/vercel/ai",
        "license": "Apache-2.0",
        "available": _VERCEL_AI_AVAILABLE,
        "capabilities": [
            "is_vercel_ai_available",
            "vercel_ai_memory_add",
            "vercel_ai_memory_search",
        ],
    }


def vercel_ai_memory_add(text: str, namespace: str = "vercel_ai") -> str:
    """Add memory using Vercel AI SDK format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vercel_ai_memory_search(query: str, namespace: str = "vercel_ai", k: int = 3) -> list:
    """Search memory using Vercel AI SDK query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# Export key symbols for easy importing
__all__ = [
    "is_vercel_ai_available",
    "vercel_ai_get_info",
    "vercel_ai_memory_add",
    "vercel_ai_memory_search",
]

# Log integration status
if _VERCEL_AI_AVAILABLE:
    _logger.info("Vercel AI SDK integration loaded successfully")
else:
    _logger.debug("Vercel AI SDK not available - integration will be no-op")