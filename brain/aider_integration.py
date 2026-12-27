"""Aider integration for OKTIMAS.

Provides select Aider capabilities integrated into the OKTIMAS framework.
Aider is an AI pair programmer that edits code in terminal.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Aider integration - only load if available
_AIDER_AVAILABLE = False

try:
    # Aider has its own package
    import aidee  # Note: the package is 'aider-chat' but pip name might vary
    _AIDER_AVAILABLE = True
except Exception:
    try:
        import aider
        _AIDER_AVAILABLE = True
    except Exception:
        _AIDER_AVAILABLE = False


def is_aider_available() -> bool:
    """Check if Aider is available in the current environment."""
    return _AIDER_AVAILABLE


def create_aider_session(repo_path, task, **kwargs):
    """Create an Aider session for code editing."""
    if not _AIDER_AVAILABLE:
        return None
    
    try:
        # Return Aider session configuration
        return {
            "repo_path": repo_path,
            "task": task,
            "mode": "ai_pair_programming",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.aider")
        _logger.error(f"Error creating Aider session: {e}")
        return None


def aider_memory_add(text: str, namespace: str = "aider") -> str:
    """Add memory using Aider format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aider_memory_search(query: str, namespace: str = "aider", k: int = 3) -> list:
    """Search memory using Aider query format, using OKTIMAS memory layer."""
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
    "is_aider_available",
    "create_aider_session",
    "aider_memory_add",
    "aider_memory_search",
]

# Log integration status
if _AIDER_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.aider")
    _logger.info("Aider integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.aider")
    _logger.debug("Aider not available - integration will be no-op")


def aider_get_info() -> dict:
    """Return aider integration info for discovery/registry."""
    return {
        "name": "Aider",
        "url": "https://github.com/Aider-AI/aider",
        "available": is_aider_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("aider_") and callable(globals()[n])
        ),
    }
