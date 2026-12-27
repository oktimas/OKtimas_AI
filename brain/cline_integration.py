"""Cline integration for OKTIMAS.

Provides select Cline capabilities integrated into the OKTIMAS framework.
Cline is an AI coding agent for VS Code.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Cline integration - only load if available
_CLINTE_AVAILABLE = False

try:
    # Cline may be referenced through various package names
    import cline  # or vscode-cline
    _CLINTE_AVAILABLE = True
except Exception:
    _CLINTE_AVAILABLE = False


def is_cline_available() -> bool:
    """Check if Cline is available in the current environment."""
    return _CLINTE_AVAILABLE


def create_cline_session(task, **kwargs):
    """Create a Cline coding session."""
    if not _CLINTE_AVAILABLE:
        return None
    
    try:
        # Return Cline session configuration
        return {
            "task": task,
            "mode": "ai_coding",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.cline")
        _logger.error(f"Error creating Cline session: {e}")
        return None


def cline_memory_add(text: str, namespace: str = "cline") -> str:
    """Add memory using Cline format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cline_memory_search(query: str, namespace: str = "cline", k: int = 3) -> list:
    """Search memory using Cline query format, using OKTIMAS memory layer."""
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
    "is_cline_available",
    "create_cline_session",
    "cline_memory_add",
    "cline_memory_search",
]

# Log integration status
if _CLINTE_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.cline")
    _logger.info("Cline integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.cline")
    _logger.debug("Cline not available - integration will be no-op")


def cline_get_info() -> dict:
    """Return cline integration info for discovery/registry."""
    return {
        "name": "Cline",
        "url": "https://github.com/cline/cline",
        "available": is_cline_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("cline_") and callable(globals()[n])
        ),
    }
