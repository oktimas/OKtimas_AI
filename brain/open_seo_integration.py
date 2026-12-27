"""open-seo integration for OKTIMAS.

open-seo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/every-app/open-seo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_SEO_URL',)
_OPEN_SEO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_SEO_ENDPOINT = _val
        break
_OPEN_SEO_AVAILABLE = bool(_OPEN_SEO_ENDPOINT)
_OPEN_SEO_IMPORT_ERROR = None if _OPEN_SEO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-seo adapter"
)


_logger = logging.getLogger("oktimas.open_seo")


def is_open_seo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_SEO_AVAILABLE


def open_seo_memory_add(text: str, namespace: str = "open_seo") -> str:
    """Store a note in the OKTIMAS memory layer under the open-seo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_seo_memory_search(query: str, namespace: str = "open_seo", k: int = 3) -> list:
    """Search OKTIMAS memory for open-seo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_seo_get_info() -> dict:
    """Return open-seo integration info for discovery/registry."""
    return {
        "name": "open-seo",
        "repo": "https://github.com/every-app/open-seo",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_SEO_AVAILABLE,
        "load_error": _OPEN_SEO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_seo_available",
            "open_seo_memory_add",
            "open_seo_memory_search",
        ],
    }


__all__ = [
    "is_open_seo_available",
    "open_seo_memory_add",
    "open_seo_memory_search",
    "open_seo_get_info",
]

if _OPEN_SEO_AVAILABLE:
    _logger.info("open-seo adapter configured")
else:
    _logger.debug("open-seo adapter not configured")
