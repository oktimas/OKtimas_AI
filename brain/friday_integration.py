"""friday integration for OKTIMAS.

friday (unverified) [7] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/amirrezasalimi/friday

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRIDAY_URL',)
_FRIDAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRIDAY_ENDPOINT = _val
        break
_FRIDAY_AVAILABLE = bool(_FRIDAY_ENDPOINT)
_FRIDAY_IMPORT_ERROR = None if _FRIDAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the friday adapter"
)


_logger = logging.getLogger("oktimas.friday")


def is_friday_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRIDAY_AVAILABLE


def friday_memory_add(text: str, namespace: str = "friday") -> str:
    """Store a note in the OKTIMAS memory layer under the friday namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def friday_memory_search(query: str, namespace: str = "friday", k: int = 3) -> list:
    """Search OKTIMAS memory for friday notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def friday_get_info() -> dict:
    """Return friday integration info for discovery/registry."""
    return {
        "name": "friday",
        "repo": "https://github.com/amirrezasalimi/friday",
        "license": "unverified",
        "kind": "adapter",
        "available": _FRIDAY_AVAILABLE,
        "load_error": _FRIDAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_friday_available",
            "friday_memory_add",
            "friday_memory_search",
        ],
    }


__all__ = [
    "is_friday_available",
    "friday_memory_add",
    "friday_memory_search",
    "friday_get_info",
]

if _FRIDAY_AVAILABLE:
    _logger.info("friday adapter configured")
else:
    _logger.debug("friday adapter not configured")
