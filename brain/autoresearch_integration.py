"""autoresearch integration for OKTIMAS.

autoresearch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/karpathy/autoresearch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTORESEARCH_URL',)
_AUTORESEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTORESEARCH_ENDPOINT = _val
        break
_AUTORESEARCH_AVAILABLE = bool(_AUTORESEARCH_ENDPOINT)
_AUTORESEARCH_IMPORT_ERROR = None if _AUTORESEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the autoresearch adapter"
)


_logger = logging.getLogger("oktimas.autoresearch")


def is_autoresearch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTORESEARCH_AVAILABLE


def autoresearch_memory_add(text: str, namespace: str = "autoresearch") -> str:
    """Store a note in the OKTIMAS memory layer under the autoresearch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autoresearch_memory_search(query: str, namespace: str = "autoresearch", k: int = 3) -> list:
    """Search OKTIMAS memory for autoresearch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autoresearch_get_info() -> dict:
    """Return autoresearch integration info for discovery/registry."""
    return {
        "name": "autoresearch",
        "repo": "https://github.com/karpathy/autoresearch",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTORESEARCH_AVAILABLE,
        "load_error": _AUTORESEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autoresearch_available",
            "autoresearch_memory_add",
            "autoresearch_memory_search",
        ],
    }


__all__ = [
    "is_autoresearch_available",
    "autoresearch_memory_add",
    "autoresearch_memory_search",
    "autoresearch_get_info",
]

if _AUTORESEARCH_AVAILABLE:
    _logger.info("autoresearch adapter configured")
else:
    _logger.debug("autoresearch adapter not configured")
