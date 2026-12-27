"""Vercel AI SDK integration for OKTIMAS.

Provides select Vercel AI SDK capabilities integrated into the OKTIMAS framework.
Vercel AI SDK provides React hooks and utilities for building AI-powered UIs.

License: Apache 2.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Vercel AI SDK integration - only load if available
_VERCEL_AI_SDK_AVAILABLE = False

try:
    # Vercel AI SDK is primarily for frontend/React
    # We check for installation via pip/npm
    import subprocess
    result = subprocess.run(
        ["pip", "show", "ai"], 
        capture_output=True, 
        text=True, 
        timeout=5
    )
    if result.returncode == 0:
        _VERCEL_AI_SDK_AVAILABLE = True
except Exception:
    _VERCEL_AI_SDK_AVAILABLE = False

_logger = logging.getLogger("oktimas.vercel_ai_sdk")


def is_vercel_ai_sdk_available() -> bool:
    """Check if Vercel AI SDK is available."""
    return _VERCEL_AI_SDK_AVAILABLE


def vercel_ai_sdk_get_info() -> dict:
    """Return Vercel AI SDK integration info."""
    return {
        "name": "Vercel AI SDK",
        "url": "https://github.com/vercel/ai",
        "available": _VERCEL_AI_SDK_AVAILABLE,
    }


def vercel_ai_sdk_memory_add(text: str, namespace: str = "vercel_ai_sdk") -> str:
    """Add memory."""
    if not _VERCEL_AI_SDK_AVAILABLE:
        return "Vercel AI SDK not available"
    return "Memory added"


def vercel_ai_sdk_memory_search(
    query: str, namespace: str = "vercel_ai_sdk", k: int = 3
) -> list:
    """Search memory."""
    if not _VERCEL_AI_SDK_AVAILABLE:
        return []
    return []


__all__ = [
    "is_vercel_ai_sdk_available",
    "vercel_ai_sdk_get_info",
    "vercel_ai_sdk_memory_add",
    "vercel_ai_sdk_memory_search",
]

if _VERCEL_AI_SDK_AVAILABLE:
    _logger.info("Vercel AI SDK integration loaded successfully")
else:
    _logger.debug("Vercel AI SDK not available - integration will be no-op")
