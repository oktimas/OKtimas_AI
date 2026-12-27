"""openclaw101 integration for OKTIMAS.

openclaw101 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mengjian-github/openclaw101

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCLAW101_URL',)
_OPENCLAW101_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCLAW101_ENDPOINT = _val
        break
_OPENCLAW101_AVAILABLE = bool(_OPENCLAW101_ENDPOINT)
_OPENCLAW101_IMPORT_ERROR = None if _OPENCLAW101_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openclaw101 adapter"
)


_logger = logging.getLogger("oktimas.openclaw101")


def is_openclaw101_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCLAW101_AVAILABLE


def openclaw101_memory_add(text: str, namespace: str = "openclaw101") -> str:
    """Store a note in the OKTIMAS memory layer under the openclaw101 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openclaw101_memory_search(query: str, namespace: str = "openclaw101", k: int = 3) -> list:
    """Search OKTIMAS memory for openclaw101 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openclaw101_get_info() -> dict:
    """Return openclaw101 integration info for discovery/registry."""
    return {
        "name": "openclaw101",
        "repo": "https://github.com/mengjian-github/openclaw101",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCLAW101_AVAILABLE,
        "load_error": _OPENCLAW101_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openclaw101_available",
            "openclaw101_memory_add",
            "openclaw101_memory_search",
        ],
    }


__all__ = [
    "is_openclaw101_available",
    "openclaw101_memory_add",
    "openclaw101_memory_search",
    "openclaw101_get_info",
]

if _OPENCLAW101_AVAILABLE:
    _logger.info("openclaw101 adapter configured")
else:
    _logger.debug("openclaw101 adapter not configured")
