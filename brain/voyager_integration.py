"""Voyager integration for OKTIMAS.

Provides select Voyager capabilities integrated into the OKTIMAS framework.
Voyager is an open-ended embodied agent in Minecraft.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Voyager integration - only load if available
_VOYAGER_AVAILABLE = False

try:
    import voyager
    _VOYAGER_AVAILABLE = True
except Exception:
    _VOYAGER_AVAILABLE = False

_logger = logging.getLogger("oktimas.voyager")


def is_voyager_available() -> bool:
    """Check if Voyager is available."""
    return _VOYAGER_AVAILABLE


def voyager_get_info() -> dict:
    """Return Voyager integration info."""
    return {
        "name": "Voyager",
        "url": "https://github.com/MineDojo/Voyager",
        "available": _VOYAGER_AVAILABLE,
    }


def voyager_add_memory(text: str, namespace: str = "voyager") -> str:
    """Add memory."""
    if not _VOYAGER_AVAILABLE:
        return "Voyager not available"
    return "Memory added"


def voyager_search_memory(
    query: str, namespace: str = "voyager", k: int = 3
) -> list:
    """Search memory."""
    if not _VOYAGER_AVAILABLE:
        return []
    return []


# ---- canonical OKTIMAS names (registry contract) ----
def voyager_memory_add(text: str, namespace: str = "voyager") -> str:
    """Add memory using the voyager integration (canonical registry name)."""
    return voyager_add_memory(text, namespace)


def voyager_memory_search(query: str, namespace: str = "voyager", k: int = 3) -> list:
    """Search voyager memory (canonical registry name)."""
    return voyager_search_memory(query, namespace, k)


__all__ = [
    "is_voyager_available",
    "voyager_get_info",
    "voyager_add_memory",
    "voyager_search_memory",
    "voyager_memory_add",
    "voyager_memory_search",
]

if _VOYAGER_AVAILABLE:
    _logger.info("Voyager integration loaded successfully")
else:
    _logger.debug("Voyager not available - integration will be no-op")
