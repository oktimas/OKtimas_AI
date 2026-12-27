"""jekyll/jekyll-admin integration for OKTIMAS.

jekyll/jekyll-admin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jekyll/jekyll-admin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JEKYLL_JEKYLL_ADMIN_URL',)
_JEKYLL_JEKYLL_ADMIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JEKYLL_JEKYLL_ADMIN_ENDPOINT = _val
        break
_JEKYLL_JEKYLL_ADMIN_AVAILABLE = bool(_JEKYLL_JEKYLL_ADMIN_ENDPOINT)
_JEKYLL_JEKYLL_ADMIN_IMPORT_ERROR = None if _JEKYLL_JEKYLL_ADMIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jekyll/jekyll-admin adapter"
)


_logger = logging.getLogger("oktimas.jekyll_jekyll_admin")


def is_jekyll_jekyll_admin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JEKYLL_JEKYLL_ADMIN_AVAILABLE


def jekyll_jekyll_admin_memory_add(text: str, namespace: str = "jekyll_jekyll_admin") -> str:
    """Store a note in the OKTIMAS memory layer under the jekyll/jekyll-admin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jekyll_jekyll_admin_memory_search(query: str, namespace: str = "jekyll_jekyll_admin", k: int = 3) -> list:
    """Search OKTIMAS memory for jekyll/jekyll-admin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jekyll_jekyll_admin_get_info() -> dict:
    """Return jekyll/jekyll-admin integration info for discovery/registry."""
    return {
        "name": "jekyll/jekyll-admin",
        "repo": "https://github.com/jekyll/jekyll-admin",
        "license": "unverified",
        "kind": "adapter",
        "available": _JEKYLL_JEKYLL_ADMIN_AVAILABLE,
        "load_error": _JEKYLL_JEKYLL_ADMIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jekyll_jekyll_admin_available",
            "jekyll_jekyll_admin_memory_add",
            "jekyll_jekyll_admin_memory_search",
        ],
    }


__all__ = [
    "is_jekyll_jekyll_admin_available",
    "jekyll_jekyll_admin_memory_add",
    "jekyll_jekyll_admin_memory_search",
    "jekyll_jekyll_admin_get_info",
]

if _JEKYLL_JEKYLL_ADMIN_AVAILABLE:
    _logger.info("jekyll/jekyll-admin adapter configured")
else:
    _logger.debug("jekyll/jekyll-admin adapter not configured")
