"""openclaw integration for OKTIMAS.

openclaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openclaw/openclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCLAW_URL',)
_OPENCLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCLAW_ENDPOINT = _val
        break
_OPENCLAW_AVAILABLE = bool(_OPENCLAW_ENDPOINT)
_OPENCLAW_IMPORT_ERROR = None if _OPENCLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openclaw adapter"
)


_logger = logging.getLogger("oktimas.openclaw")


def is_openclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCLAW_AVAILABLE


def openclaw_memory_add(text: str, namespace: str = "openclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the openclaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openclaw_memory_search(query: str, namespace: str = "openclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for openclaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openclaw_get_info() -> dict:
    """Return openclaw integration info for discovery/registry."""
    return {
        "name": "openclaw",
        "repo": "https://github.com/openclaw/openclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCLAW_AVAILABLE,
        "load_error": _OPENCLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openclaw_available",
            "openclaw_memory_add",
            "openclaw_memory_search",
        ],
    }


__all__ = [
    "is_openclaw_available",
    "openclaw_memory_add",
    "openclaw_memory_search",
    "openclaw_get_info",
]

if _OPENCLAW_AVAILABLE:
    _logger.info("openclaw adapter configured")
else:
    _logger.debug("openclaw adapter not configured")
