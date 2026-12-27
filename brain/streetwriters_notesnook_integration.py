"""streetwriters/notesnook integration for OKTIMAS.

streetwriters/notesnook (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/streetwriters/notesnook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STREETWRITERS_NOTESNOOK_URL',)
_STREETWRITERS_NOTESNOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STREETWRITERS_NOTESNOOK_ENDPOINT = _val
        break
_STREETWRITERS_NOTESNOOK_AVAILABLE = bool(_STREETWRITERS_NOTESNOOK_ENDPOINT)
_STREETWRITERS_NOTESNOOK_IMPORT_ERROR = None if _STREETWRITERS_NOTESNOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the streetwriters/notesnook adapter"
)


_logger = logging.getLogger("oktimas.streetwriters_notesnook")


def is_streetwriters_notesnook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STREETWRITERS_NOTESNOOK_AVAILABLE


def streetwriters_notesnook_memory_add(text: str, namespace: str = "streetwriters_notesnook") -> str:
    """Store a note in the OKTIMAS memory layer under the streetwriters/notesnook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def streetwriters_notesnook_memory_search(query: str, namespace: str = "streetwriters_notesnook", k: int = 3) -> list:
    """Search OKTIMAS memory for streetwriters/notesnook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def streetwriters_notesnook_get_info() -> dict:
    """Return streetwriters/notesnook integration info for discovery/registry."""
    return {
        "name": "streetwriters/notesnook",
        "repo": "https://github.com/streetwriters/notesnook",
        "license": "unverified",
        "kind": "adapter",
        "available": _STREETWRITERS_NOTESNOOK_AVAILABLE,
        "load_error": _STREETWRITERS_NOTESNOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_streetwriters_notesnook_available",
            "streetwriters_notesnook_memory_add",
            "streetwriters_notesnook_memory_search",
        ],
    }


__all__ = [
    "is_streetwriters_notesnook_available",
    "streetwriters_notesnook_memory_add",
    "streetwriters_notesnook_memory_search",
    "streetwriters_notesnook_get_info",
]

if _STREETWRITERS_NOTESNOOK_AVAILABLE:
    _logger.info("streetwriters/notesnook adapter configured")
else:
    _logger.debug("streetwriters/notesnook adapter not configured")
