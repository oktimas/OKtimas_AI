"""hireburn integration for OKTIMAS.

hireburn (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arsentev-ai/hireburn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIREBURN_URL',)
_HIREBURN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIREBURN_ENDPOINT = _val
        break
_HIREBURN_AVAILABLE = bool(_HIREBURN_ENDPOINT)
_HIREBURN_IMPORT_ERROR = None if _HIREBURN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hireburn adapter"
)


_logger = logging.getLogger("oktimas.hireburn")


def is_hireburn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIREBURN_AVAILABLE


def hireburn_memory_add(text: str, namespace: str = "hireburn") -> str:
    """Store a note in the OKTIMAS memory layer under the hireburn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hireburn_memory_search(query: str, namespace: str = "hireburn", k: int = 3) -> list:
    """Search OKTIMAS memory for hireburn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hireburn_get_info() -> dict:
    """Return hireburn integration info for discovery/registry."""
    return {
        "name": "hireburn",
        "repo": "https://github.com/arsentev-ai/hireburn",
        "license": "unverified",
        "kind": "adapter",
        "available": _HIREBURN_AVAILABLE,
        "load_error": _HIREBURN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hireburn_available",
            "hireburn_memory_add",
            "hireburn_memory_search",
        ],
    }


__all__ = [
    "is_hireburn_available",
    "hireburn_memory_add",
    "hireburn_memory_search",
    "hireburn_get_info",
]

if _HIREBURN_AVAILABLE:
    _logger.info("hireburn adapter configured")
else:
    _logger.debug("hireburn adapter not configured")
