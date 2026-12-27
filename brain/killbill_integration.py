"""Kill Bill integration for OKTIMAS.

Provides Kill Bill capabilities integrated into the OKTIMAS framework.
Open-source subscription billing

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/killbill/killbill
"""

from __future__ import annotations

import logging
import os

# Kill Bill integration - only load if available
_KILLBILL_AVAILABLE = False
_KILLBILL_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_KILLBILL_AVAILABLE = False
_KILLBILL_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.killbill")


def is_killbill_available() -> bool:
    """Check if Kill Bill is available in the current environment."""
    return _KILLBILL_AVAILABLE


def killbill_memory_add(text: str, namespace: str = "killbill") -> str:
    """Add memory using Kill Bill namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def killbill_memory_search(query: str, namespace: str = "killbill", k: int = 3) -> list:
    """Search memory using Kill Bill query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def killbill_get_info() -> dict:
    """Return Kill Bill integration info for discovery/registry."""
    info = {
        "name": "Kill Bill",
        "repo": "https://github.com/killbill/killbill",
        "license": "Apache-2.0",
        "available": _KILLBILL_AVAILABLE,
        "load_error": _KILLBILL_IMPORT_ERROR,
        "capabilities": [
            "is_killbill_available",
            "killbill_memory_add",
            "killbill_memory_search",
        ],
    }
    info["env_required"] = ['KILLBILL_URL', 'KILLBILL_API_KEY']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['KILLBILL_URL', 'KILLBILL_API_KEY']}
    return info


__all__ = [
    "is_killbill_available",
    "killbill_memory_add",
    "killbill_memory_search",
    "killbill_get_info",
]

if _KILLBILL_AVAILABLE:
    _logger.info("Kill Bill integration loaded successfully")
else:
    _logger.debug("Kill Bill not available - integration will be no-op")
