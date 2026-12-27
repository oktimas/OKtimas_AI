"""E2B integration for OKTIMAS.

Provides select E2B capabilities integrated into the OKTIMAS framework.
E2B enables secure code execution in sandboxed environments.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/e2b-dev/E2B
"""

from __future__ import annotations

import logging

# E2B integration - only load if available
_E2B_AVAILABLE = False

try:
    # E2B has its own package
    from e2b.sdk import actions  # e2b
    _E2B_AVAILABLE = True
except Exception:
    try:
        import e2b  # e2b
        _E2B_AVAILABLE = True
    except Exception:
        _E2B_AVAILABLE = False

_logger = logging.getLogger("oktimas.e2b")


def is_e2b_available() -> bool:
    """Check if E2B is available in the current environment."""
    return _E2B_AVAILABLE


def create_sandbox_session(**kwargs):
    """Create an E2B sandbox for code execution."""
    if not _E2B_AVAILABLE:
        return None
    
    try:
        # e2b >=1.x: Sandbox lives at top-level (e2b.Sandbox), created via
        # Sandbox.create() (cloud sandbox — needs E2B_API_KEY env var).
        import e2b as _e2b
        Sandbox = getattr(_e2b, "Sandbox", None)
        if Sandbox is None:  # e2b <1.x legacy path
            from e2b.sandbox import Sandbox

        sandbox = Sandbox.create()
        
        return {
            "sandbox": sandbox,
            "mode": "sandboxed_execution",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.e2b")
        _logger.error(f"Error creating E2B sandbox: {e}")
        return None


def e2b_memory_add(text: str, namespace: str = "e2b") -> str:
    """Add memory using E2B format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def e2b_memory_search(query: str, namespace: str = "e2b", k: int = 3) -> list:
    """Search memory using E2B query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def e2b_get_info() -> dict:
    """Return E2B integration info for discovery/registry."""
    return {
        "name": "E2B",
        "repo": "https://github.com/e2b-dev/E2B",
        "license": "MIT",
        "available": _E2B_AVAILABLE,
        "capabilities": [
            "is_e2b_available",
            "create_sandbox_session",
            "e2b_memory_add",
            "e2b_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_e2b_available",
    "e2b_get_info",
    "create_sandbox_session",
    "e2b_memory_add",
    "e2b_memory_search",
]

# Log integration status
if _E2B_AVAILABLE:
    _logger.info("E2B integration loaded successfully")
else:
    pass  # no-op fallback
