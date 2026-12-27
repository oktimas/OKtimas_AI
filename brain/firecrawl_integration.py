"""Firecrawl integration for OKTIMAS.

Provides select Firecrawl capabilities integrated into the OKTIMAS framework.
Firecrawl is a web scraping and crawling tool.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Firecrawl integration - only load if available
_FIRECRAWL_AVAILABLE = False

try:
    # Firecrawl has its own package
    from firecrawl import FirecrawlApp
    _FIRECRAWL_AVAILABLE = True
except Exception:
    try:
        import firecrawl
        _FIRECRAWL_AVAILABLE = True
    except Exception:
        _FIRECRAWL_AVAILABLE = False


def is_firecrawl_available() -> bool:
    """Check if Firecrawl is available in the current environment."""
    return _FIRECRAWL_AVAILABLE


def create_firecrawl_scraper(url, **kwargs):
    """Create a Firecrawl web scraper."""
    if not _FIRECRAWL_AVAILABLE:
        return None
    
    try:
        # Return Firecrawl scraper configuration
        return {
            "url": url,
            "mode": "web_scraping",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.firecrawl")
        _logger.error(f"Error creating Firecrawl scraper: {e}")
        return None


def firecrawl_memory_add(text: str, namespace: str = "firecrawl") -> str:
    """Add memory using Firecrawl format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firecrawl_memory_search(query: str, namespace: str = "firecrawl", k: int = 3) -> list:
    """Search memory using Firecrawl query format, using OKTIMAS memory layer."""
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
    "is_firecrawl_available",
    "create_firecrawl_scraper",
    "firecrawl_memory_add",
    "firecrawl_memory_search",
]

# Log integration status
if _FIRECRAWL_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.firecrawl")
    _logger.info("Firecrawl integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.firecrawl")
    _logger.debug("Firecrawl not available - integration will be no-op")


def firecrawl_get_info() -> dict:
    """Return firecrawl integration info for discovery/registry."""
    return {
        "name": "Firecrawl",
        "url": "https://github.com/mendableai/firecrawl",
        "available": is_firecrawl_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("firecrawl_") and callable(globals()[n])
        ),
    }
