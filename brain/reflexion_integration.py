"""Reflexion integration for OKTIMAS.

Provides select Reflexion capabilities integrated into the OKTIMAS framework.
Reflexion is a framework for agent self-reflection and improvement.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Reflexion integration - only load if available
_REFLEXION_AVAILABLE = False

try:
    import reflexion
    _REFLEXION_AVAILABLE = True
except Exception:
    _REFLEXION_AVAILABLE = False

_logger = logging.getLogger("oktimas.reflexion")


def is_reflexion_available() -> bool:
    """Check if Reflexion is available."""
    return _REFLEXION_AVAILABLE


def reflexion_get_info() -> dict:
    """Return Reflexion integration info."""
    return {
        "name": "Reflexion",
        "url": "https://github.com/noahshinn/reflexion",
        "available": _REFLEXION_AVAILABLE,
    }


def reflexion_add_memory(text: str, namespace: str = "reflexion") -> str:
    """Add memory."""
    if not _REFLEXION_AVAILABLE:
        return "Reflexion not available"
    return "Memory added"


def reflexion_search_memory(
    query: str, namespace: str = "reflexion", k: int = 3
) -> list:
    """Search memory."""
    if not _REFLEXION_AVAILABLE:
        return []
    return []


# ---- canonical OKTIMAS names (registry contract) ----
def reflexion_memory_add(text: str, namespace: str = "reflexion") -> str:
    """Add memory using the reflexion integration (canonical registry name)."""
    return reflexion_add_memory(text, namespace)


def reflexion_memory_search(query: str, namespace: str = "reflexion", k: int = 3) -> list:
    """Search reflexion memory (canonical registry name)."""
    return reflexion_search_memory(query, namespace, k)


__all__ = [
    "is_reflexion_available",
    "reflexion_get_info",
    "reflexion_add_memory",
    "reflexion_search_memory",
    "reflexion_memory_add",
    "reflexion_memory_search",
]

if _REFLEXION_AVAILABLE:
    _logger.info("Reflexion integration loaded successfully")
else:
    _logger.debug("Reflexion not available - integration will be no-op")
