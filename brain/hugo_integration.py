"""Hugo integration for OKTIMAS.

Hugo (unverified) [752] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gohugoio/hugo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HUGO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUGO_ENDPOINT = _val
        break
_HUGO_AVAILABLE = bool(_HUGO_ENDPOINT)
_HUGO_IMPORT_ERROR = None if _HUGO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hugo adapter"
)


_logger = logging.getLogger("oktimas.hugo")


def is_hugo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUGO_AVAILABLE


def hugo_memory_add(text: str, namespace: str = "hugo") -> str:
    """Store a note in the OKTIMAS memory layer under the Hugo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hugo_memory_search(query: str, namespace: str = "hugo", k: int = 3) -> list:
    """Search OKTIMAS memory for Hugo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hugo_get_info() -> dict:
    """Return Hugo integration info for discovery/registry."""
    return {
        "name": "Hugo",
        "repo": "https://github.com/gohugoio/hugo",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUGO_AVAILABLE,
        "load_error": _HUGO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hugo_available",
            "hugo_memory_add",
            "hugo_memory_search",
        ],
    }


__all__ = [
    "is_hugo_available",
    "hugo_memory_add",
    "hugo_memory_search",
    "hugo_get_info",
]

if _HUGO_AVAILABLE:
    _logger.info("Hugo adapter configured")
else:
    _logger.debug("Hugo adapter not configured")
