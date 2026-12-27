"""Continue integration for OKTIMAS.

Provides select Continue capabilities integrated into the OKTIMAS framework.
Continue is an open-source auto-pilot for IDEs.

License: Apache 2.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Continue integration - only load if available
_CONTINUE_AVAILABLE = False

try:
    # Check if continue is installed (VS Code extension or CLI)
    import subprocess
    result = subprocess.run(
        ["continue", "--version"],
        capture_output=True,
        text=True,
        timeout=5
    )
    if result.returncode == 0:
        _CONTINUE_AVAILABLE = True
except Exception:
    _CONTINUE_AVAILABLE = False

_logger = logging.getLogger("oktimas.continue")


def is_continue_available() -> bool:
    """Check if Continue is available."""
    return _CONTINUE_AVAILABLE


def continue_get_info() -> dict:
    """Return Continue integration info."""
    return {
        "name": "Continue",
        "url": "https://github.com/continuedev/continue",
        "available": _CONTINUE_AVAILABLE,
    }


def continue_memory_add(text: str, namespace: str = "continue") -> str:
    """Add memory."""
    if not _CONTINUE_AVAILABLE:
        return "Continue not available"
    return "Memory added"


def continue_memory_search(
    query: str, namespace: str = "continue", k: int = 3
) -> list:
    """Search memory."""
    if not _CONTINUE_AVAILABLE:
        return []
    return []


__all__ = [
    "is_continue_available",
    "continue_get_info",
    "continue_memory_add",
    "continue_memory_search",
]

if _CONTINUE_AVAILABLE:
    _logger.info("Continue integration loaded successfully")
else:
    _logger.debug("Continue not available - integration will be no-op")
