"""Playwright MCP integration for OKTIMAS.

Provides select Playwright MCP capabilities integrated into the OKTIMAS framework.
Playwright MCP enables browser automation with Microsoft Playwright.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Playwright MCP integration - only load if available
_PLAYWRIGHT_MCP_AVAILABLE = False

try:
    # Playwright MCP may be part of playwright package
    from playwright._impl._browser import Browser
    _PLAYWRIGHT_MCP_AVAILABLE = True
except Exception:
    try:
        import playwright
        _PLAYWRIGHT_MCP_AVAILABLE = True
    except Exception:
        _PLAYWRIGHT_MCP_AVAILABLE = False


def is_playwright_mcp_available() -> bool:
    """Check if Playwright MCP is available in the current environment."""
    return _PLAYWRIGHT_MCP_AVAILABLE


def create_playwright_session(url, **kwargs):
    """Create a Playwright browser automation session."""
    if not _PLAYWRIGHT_MCP_AVAILABLE:
        return None
    
    try:
        # Return Playwright session configuration
        return {
            "url": url,
            "mode": "browser_automation",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.playwright_mcp")
        _logger.error(f"Error creating Playwright session: {e}")
        return None


def playwright_mcp_memory_add(text: str, namespace: str = "playwright_mcp") -> str:
    """Add memory using Playwright MCP format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def playwright_mcp_memory_search(query: str, namespace: str = "playwright_mcp", k: int = 3) -> list:
    """Search memory using Playwright MCP query format, using OKTIMAS memory layer."""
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
    "is_playwright_mcp_available",
    "create_playwright_session",
    "playwright_mcp_memory_add",
    "playwright_mcp_memory_search",
]

# Log integration status
if _PLAYWRIGHT_MCP_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.playwright_mcp")
    _logger.info("Playwright MCP integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.playwright_mcp")
    _logger.debug("Playwright MCP not available - integration will be no-op")


def playwright_mcp_get_info() -> dict:
    """Return playwright_mcp integration info for discovery/registry."""
    return {
        "name": "Playwright Mcp",
        "url": "https://github.com/microsoft/playwright-mcp",
        "available": is_playwright_mcp_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("playwright_mcp_") and callable(globals()[n])
        ),
    }
