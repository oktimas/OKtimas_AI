"""cncjs/cncjs integration for OKTIMAS.

cncjs/cncjs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cncjs/cncjs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CNCJS_CNCJS_URL',)
_CNCJS_CNCJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CNCJS_CNCJS_ENDPOINT = _val
        break
_CNCJS_CNCJS_AVAILABLE = bool(_CNCJS_CNCJS_ENDPOINT)
_CNCJS_CNCJS_IMPORT_ERROR = None if _CNCJS_CNCJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cncjs/cncjs adapter"
)


_logger = logging.getLogger("oktimas.cncjs_cncjs")


def is_cncjs_cncjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CNCJS_CNCJS_AVAILABLE


def cncjs_cncjs_memory_add(text: str, namespace: str = "cncjs_cncjs") -> str:
    """Store a note in the OKTIMAS memory layer under the cncjs/cncjs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cncjs_cncjs_memory_search(query: str, namespace: str = "cncjs_cncjs", k: int = 3) -> list:
    """Search OKTIMAS memory for cncjs/cncjs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cncjs_cncjs_get_info() -> dict:
    """Return cncjs/cncjs integration info for discovery/registry."""
    return {
        "name": "cncjs/cncjs",
        "repo": "https://github.com/cncjs/cncjs",
        "license": "unverified",
        "kind": "adapter",
        "available": _CNCJS_CNCJS_AVAILABLE,
        "load_error": _CNCJS_CNCJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cncjs_cncjs_available",
            "cncjs_cncjs_memory_add",
            "cncjs_cncjs_memory_search",
        ],
    }


__all__ = [
    "is_cncjs_cncjs_available",
    "cncjs_cncjs_memory_add",
    "cncjs_cncjs_memory_search",
    "cncjs_cncjs_get_info",
]

if _CNCJS_CNCJS_AVAILABLE:
    _logger.info("cncjs/cncjs adapter configured")
else:
    _logger.debug("cncjs/cncjs adapter not configured")
