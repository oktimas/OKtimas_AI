"""Jan integration for OKTIMAS.

Jan (unverified) [311] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/janhq/jan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JAN_URL',)
_JAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JAN_ENDPOINT = _val
        break
_JAN_AVAILABLE = bool(_JAN_ENDPOINT)
_JAN_IMPORT_ERROR = None if _JAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jan adapter"
)


_logger = logging.getLogger("oktimas.jan")


def is_jan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JAN_AVAILABLE


def jan_memory_add(text: str, namespace: str = "jan") -> str:
    """Store a note in the OKTIMAS memory layer under the Jan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jan_memory_search(query: str, namespace: str = "jan", k: int = 3) -> list:
    """Search OKTIMAS memory for Jan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jan_get_info() -> dict:
    """Return Jan integration info for discovery/registry."""
    return {
        "name": "Jan",
        "repo": "https://github.com/janhq/jan",
        "license": "unverified",
        "kind": "adapter",
        "available": _JAN_AVAILABLE,
        "load_error": _JAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jan_available",
            "jan_memory_add",
            "jan_memory_search",
        ],
    }


__all__ = [
    "is_jan_available",
    "jan_memory_add",
    "jan_memory_search",
    "jan_get_info",
]

if _JAN_AVAILABLE:
    _logger.info("Jan adapter configured")
else:
    _logger.debug("Jan adapter not configured")
