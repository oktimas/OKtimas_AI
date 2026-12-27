"""nuxt/content integration for OKTIMAS.

nuxt/content (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nuxt/content

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUXT_CONTENT_URL',)
_NUXT_CONTENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUXT_CONTENT_ENDPOINT = _val
        break
_NUXT_CONTENT_AVAILABLE = bool(_NUXT_CONTENT_ENDPOINT)
_NUXT_CONTENT_IMPORT_ERROR = None if _NUXT_CONTENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nuxt/content adapter"
)


_logger = logging.getLogger("oktimas.nuxt_content")


def is_nuxt_content_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUXT_CONTENT_AVAILABLE


def nuxt_content_memory_add(text: str, namespace: str = "nuxt_content") -> str:
    """Store a note in the OKTIMAS memory layer under the nuxt/content namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuxt_content_memory_search(query: str, namespace: str = "nuxt_content", k: int = 3) -> list:
    """Search OKTIMAS memory for nuxt/content notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuxt_content_get_info() -> dict:
    """Return nuxt/content integration info for discovery/registry."""
    return {
        "name": "nuxt/content",
        "repo": "https://github.com/nuxt/content",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUXT_CONTENT_AVAILABLE,
        "load_error": _NUXT_CONTENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuxt_content_available",
            "nuxt_content_memory_add",
            "nuxt_content_memory_search",
        ],
    }


__all__ = [
    "is_nuxt_content_available",
    "nuxt_content_memory_add",
    "nuxt_content_memory_search",
    "nuxt_content_get_info",
]

if _NUXT_CONTENT_AVAILABLE:
    _logger.info("nuxt/content adapter configured")
else:
    _logger.debug("nuxt/content adapter not configured")
