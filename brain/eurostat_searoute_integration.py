"""eurostat/searoute integration for OKTIMAS.

eurostat/searoute (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eurostat/searoute

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EUROSTAT_SEAROUTE_URL',)
_EUROSTAT_SEAROUTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EUROSTAT_SEAROUTE_ENDPOINT = _val
        break
_EUROSTAT_SEAROUTE_AVAILABLE = bool(_EUROSTAT_SEAROUTE_ENDPOINT)
_EUROSTAT_SEAROUTE_IMPORT_ERROR = None if _EUROSTAT_SEAROUTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eurostat/searoute adapter"
)


_logger = logging.getLogger("oktimas.eurostat_searoute")


def is_eurostat_searoute_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EUROSTAT_SEAROUTE_AVAILABLE


def eurostat_searoute_memory_add(text: str, namespace: str = "eurostat_searoute") -> str:
    """Store a note in the OKTIMAS memory layer under the eurostat/searoute namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eurostat_searoute_memory_search(query: str, namespace: str = "eurostat_searoute", k: int = 3) -> list:
    """Search OKTIMAS memory for eurostat/searoute notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eurostat_searoute_get_info() -> dict:
    """Return eurostat/searoute integration info for discovery/registry."""
    return {
        "name": "eurostat/searoute",
        "repo": "https://github.com/eurostat/searoute",
        "license": "unverified",
        "kind": "adapter",
        "available": _EUROSTAT_SEAROUTE_AVAILABLE,
        "load_error": _EUROSTAT_SEAROUTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eurostat_searoute_available",
            "eurostat_searoute_memory_add",
            "eurostat_searoute_memory_search",
        ],
    }


__all__ = [
    "is_eurostat_searoute_available",
    "eurostat_searoute_memory_add",
    "eurostat_searoute_memory_search",
    "eurostat_searoute_get_info",
]

if _EUROSTAT_SEAROUTE_AVAILABLE:
    _logger.info("eurostat/searoute adapter configured")
else:
    _logger.debug("eurostat/searoute adapter not configured")
