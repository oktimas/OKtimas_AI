"""duf integration for OKTIMAS.

duf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/muesli/duf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DUF_URL',)
_DUF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DUF_ENDPOINT = _val
        break
_DUF_AVAILABLE = bool(_DUF_ENDPOINT)
_DUF_IMPORT_ERROR = None if _DUF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the duf adapter"
)


_logger = logging.getLogger("oktimas.duf")


def is_duf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DUF_AVAILABLE


def duf_memory_add(text: str, namespace: str = "duf") -> str:
    """Store a note in the OKTIMAS memory layer under the duf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def duf_memory_search(query: str, namespace: str = "duf", k: int = 3) -> list:
    """Search OKTIMAS memory for duf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def duf_get_info() -> dict:
    """Return duf integration info for discovery/registry."""
    return {
        "name": "duf",
        "repo": "https://github.com/muesli/duf",
        "license": "unverified",
        "kind": "adapter",
        "available": _DUF_AVAILABLE,
        "load_error": _DUF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_duf_available",
            "duf_memory_add",
            "duf_memory_search",
        ],
    }


__all__ = [
    "is_duf_available",
    "duf_memory_add",
    "duf_memory_search",
    "duf_get_info",
]

if _DUF_AVAILABLE:
    _logger.info("duf adapter configured")
else:
    _logger.debug("duf adapter not configured")
