"""snowdrift/snowdrift integration for OKTIMAS.

snowdrift/snowdrift (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snowdrift/snowdrift

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SNOWDRIFT_SNOWDRIFT_URL',)
_SNOWDRIFT_SNOWDRIFT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SNOWDRIFT_SNOWDRIFT_ENDPOINT = _val
        break
_SNOWDRIFT_SNOWDRIFT_AVAILABLE = bool(_SNOWDRIFT_SNOWDRIFT_ENDPOINT)
_SNOWDRIFT_SNOWDRIFT_IMPORT_ERROR = None if _SNOWDRIFT_SNOWDRIFT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the snowdrift/snowdrift adapter"
)


_logger = logging.getLogger("oktimas.snowdrift_snowdrift")


def is_snowdrift_snowdrift_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SNOWDRIFT_SNOWDRIFT_AVAILABLE


def snowdrift_snowdrift_memory_add(text: str, namespace: str = "snowdrift_snowdrift") -> str:
    """Store a note in the OKTIMAS memory layer under the snowdrift/snowdrift namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def snowdrift_snowdrift_memory_search(query: str, namespace: str = "snowdrift_snowdrift", k: int = 3) -> list:
    """Search OKTIMAS memory for snowdrift/snowdrift notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def snowdrift_snowdrift_get_info() -> dict:
    """Return snowdrift/snowdrift integration info for discovery/registry."""
    return {
        "name": "snowdrift/snowdrift",
        "repo": "https://github.com/snowdrift/snowdrift",
        "license": "unverified",
        "kind": "adapter",
        "available": _SNOWDRIFT_SNOWDRIFT_AVAILABLE,
        "load_error": _SNOWDRIFT_SNOWDRIFT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_snowdrift_snowdrift_available",
            "snowdrift_snowdrift_memory_add",
            "snowdrift_snowdrift_memory_search",
        ],
    }


__all__ = [
    "is_snowdrift_snowdrift_available",
    "snowdrift_snowdrift_memory_add",
    "snowdrift_snowdrift_memory_search",
    "snowdrift_snowdrift_get_info",
]

if _SNOWDRIFT_SNOWDRIFT_AVAILABLE:
    _logger.info("snowdrift/snowdrift adapter configured")
else:
    _logger.debug("snowdrift/snowdrift adapter not configured")
