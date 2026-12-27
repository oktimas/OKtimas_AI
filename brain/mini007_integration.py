"""mini007 integration for OKTIMAS.

mini007 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/feddelegrand7/mini007

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINI007_URL',)
_MINI007_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINI007_ENDPOINT = _val
        break
_MINI007_AVAILABLE = bool(_MINI007_ENDPOINT)
_MINI007_IMPORT_ERROR = None if _MINI007_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mini007 adapter"
)


_logger = logging.getLogger("oktimas.mini007")


def is_mini007_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINI007_AVAILABLE


def mini007_memory_add(text: str, namespace: str = "mini007") -> str:
    """Store a note in the OKTIMAS memory layer under the mini007 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mini007_memory_search(query: str, namespace: str = "mini007", k: int = 3) -> list:
    """Search OKTIMAS memory for mini007 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mini007_get_info() -> dict:
    """Return mini007 integration info for discovery/registry."""
    return {
        "name": "mini007",
        "repo": "https://github.com/feddelegrand7/mini007",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINI007_AVAILABLE,
        "load_error": _MINI007_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mini007_available",
            "mini007_memory_add",
            "mini007_memory_search",
        ],
    }


__all__ = [
    "is_mini007_available",
    "mini007_memory_add",
    "mini007_memory_search",
    "mini007_get_info",
]

if _MINI007_AVAILABLE:
    _logger.info("mini007 adapter configured")
else:
    _logger.debug("mini007 adapter not configured")
