"""Browser Use integration for OKTIMAS.

Provides select Browser Use capabilities integrated into the OKTIMAS framework.
Browser Use enables browser automation for AI agents.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
import os
import warnings

logger = logging.getLogger("oktimas.browser_use")

# Browser Use integration - only load if available
_BROWSER_USE_AVAILABLE = False

try:
    # Browser Use has its own package
    from browser_use import Browser, Controller
    _BROWSER_USE_AVAILABLE = True
except Exception:
    try:
        import browser_use
        _BROWSER_USE_AVAILABLE = True
    except Exception:
        _BROWSER_USE_AVAILABLE = False
except Exception as _bu_exc:  # noqa: BLE001
    # Windows par browser_use import ke waqt `\tmp\...` mkdir karne ki koshish
    # karta hai -> PermissionError [WinError 5]. Optional dep kabhi core na tode.
    logger.warning("browser_use unavailable (import error): %s", _bu_exc)
    _BROWSER_USE_AVAILABLE = False


def is_browser_use_available() -> bool:
    """Check if Browser Use is available in the current environment."""
    return _BROWSER_USE_AVAILABLE


def create_browser_session(url, **kwargs):
    """Create a browser automation session."""
    if not _BROWSER_USE_AVAILABLE:
        return None
    
    try:
        # Return browser session configuration
        return {
            "url": url,
            "mode": "browser_automation",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.browser_use")
        _logger.error(f"Error creating browser session: {e}")
        return None


def browser_use_memory_add(text: str, namespace: str = "browser_use") -> str:
    """Add memory using Browser Use format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browser_use_memory_search(query: str, namespace: str = "browser_use", k: int = 3) -> list:
    """Search memory using Browser Use query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browser_use_get_info() -> dict:
    """Return browser-use integration info for discovery/registry."""
    return {
        "name": "browser-use",
        "repo": "https://github.com/browser-use/browser-use",
        "license": "MIT",
        "available": _BROWSER_USE_AVAILABLE,
        "capabilities": [
            "is_browser_use_available",
            "create_browser_session",
            "browser_use_memory_add",
            "browser_use_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_browser_use_available",
    "browser_use_get_info",
    "create_browser_session",
    "browser_use_memory_add",
    "browser_use_memory_search",
]

# Log integration status
if _BROWSER_USE_AVAILABLE:
    logger.info("browser-use integration loaded successfully")
else:
    logger.debug("browser-use not available - integration will be no-op")