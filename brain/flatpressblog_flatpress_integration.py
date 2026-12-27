"""flatpressblog/flatpress integration for OKTIMAS.

flatpressblog/flatpress (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/flatpressblog/flatpress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLATPRESSBLOG_FLATPRESS_URL',)
_FLATPRESSBLOG_FLATPRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLATPRESSBLOG_FLATPRESS_ENDPOINT = _val
        break
_FLATPRESSBLOG_FLATPRESS_AVAILABLE = bool(_FLATPRESSBLOG_FLATPRESS_ENDPOINT)
_FLATPRESSBLOG_FLATPRESS_IMPORT_ERROR = None if _FLATPRESSBLOG_FLATPRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the flatpressblog/flatpress adapter"
)


_logger = logging.getLogger("oktimas.flatpressblog_flatpress")


def is_flatpressblog_flatpress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLATPRESSBLOG_FLATPRESS_AVAILABLE


def flatpressblog_flatpress_memory_add(text: str, namespace: str = "flatpressblog_flatpress") -> str:
    """Store a note in the OKTIMAS memory layer under the flatpressblog/flatpress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flatpressblog_flatpress_memory_search(query: str, namespace: str = "flatpressblog_flatpress", k: int = 3) -> list:
    """Search OKTIMAS memory for flatpressblog/flatpress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flatpressblog_flatpress_get_info() -> dict:
    """Return flatpressblog/flatpress integration info for discovery/registry."""
    return {
        "name": "flatpressblog/flatpress",
        "repo": "https://github.com/flatpressblog/flatpress",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLATPRESSBLOG_FLATPRESS_AVAILABLE,
        "load_error": _FLATPRESSBLOG_FLATPRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flatpressblog_flatpress_available",
            "flatpressblog_flatpress_memory_add",
            "flatpressblog_flatpress_memory_search",
        ],
    }


__all__ = [
    "is_flatpressblog_flatpress_available",
    "flatpressblog_flatpress_memory_add",
    "flatpressblog_flatpress_memory_search",
    "flatpressblog_flatpress_get_info",
]

if _FLATPRESSBLOG_FLATPRESS_AVAILABLE:
    _logger.info("flatpressblog/flatpress adapter configured")
else:
    _logger.debug("flatpressblog/flatpress adapter not configured")
