"""Open Collective API integration for OKTIMAS.

Open Collective API (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opencollective/opencollective-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_COLLECTIVE_API_URL',)
_OPEN_COLLECTIVE_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_COLLECTIVE_API_ENDPOINT = _val
        break
_OPEN_COLLECTIVE_API_AVAILABLE = bool(_OPEN_COLLECTIVE_API_ENDPOINT)
_OPEN_COLLECTIVE_API_IMPORT_ERROR = None if _OPEN_COLLECTIVE_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Collective API adapter"
)


_logger = logging.getLogger("oktimas.open_collective_api")


def is_open_collective_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_COLLECTIVE_API_AVAILABLE


def open_collective_api_memory_add(text: str, namespace: str = "open_collective_api") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Collective API namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_collective_api_memory_search(query: str, namespace: str = "open_collective_api", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Collective API notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_collective_api_get_info() -> dict:
    """Return Open Collective API integration info for discovery/registry."""
    return {
        "name": "Open Collective API",
        "repo": "https://github.com/opencollective/opencollective-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_COLLECTIVE_API_AVAILABLE,
        "load_error": _OPEN_COLLECTIVE_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_collective_api_available",
            "open_collective_api_memory_add",
            "open_collective_api_memory_search",
        ],
    }


__all__ = [
    "is_open_collective_api_available",
    "open_collective_api_memory_add",
    "open_collective_api_memory_search",
    "open_collective_api_get_info",
]

if _OPEN_COLLECTIVE_API_AVAILABLE:
    _logger.info("Open Collective API adapter configured")
else:
    _logger.debug("Open Collective API adapter not configured")
