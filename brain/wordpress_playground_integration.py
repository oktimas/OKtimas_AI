"""WordPress/playground integration for OKTIMAS.

WordPress/playground (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WordPress/playground

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WORDPRESS_PLAYGROUND_URL',)
_WORDPRESS_PLAYGROUND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WORDPRESS_PLAYGROUND_ENDPOINT = _val
        break
_WORDPRESS_PLAYGROUND_AVAILABLE = bool(_WORDPRESS_PLAYGROUND_ENDPOINT)
_WORDPRESS_PLAYGROUND_IMPORT_ERROR = None if _WORDPRESS_PLAYGROUND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WordPress/playground adapter"
)


_logger = logging.getLogger("oktimas.wordpress_playground")


def is_wordpress_playground_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WORDPRESS_PLAYGROUND_AVAILABLE


def wordpress_playground_memory_add(text: str, namespace: str = "wordpress_playground") -> str:
    """Store a note in the OKTIMAS memory layer under the WordPress/playground namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wordpress_playground_memory_search(query: str, namespace: str = "wordpress_playground", k: int = 3) -> list:
    """Search OKTIMAS memory for WordPress/playground notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wordpress_playground_get_info() -> dict:
    """Return WordPress/playground integration info for discovery/registry."""
    return {
        "name": "WordPress/playground",
        "repo": "https://github.com/WordPress/playground",
        "license": "unverified",
        "kind": "adapter",
        "available": _WORDPRESS_PLAYGROUND_AVAILABLE,
        "load_error": _WORDPRESS_PLAYGROUND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wordpress_playground_available",
            "wordpress_playground_memory_add",
            "wordpress_playground_memory_search",
        ],
    }


__all__ = [
    "is_wordpress_playground_available",
    "wordpress_playground_memory_add",
    "wordpress_playground_memory_search",
    "wordpress_playground_get_info",
]

if _WORDPRESS_PLAYGROUND_AVAILABLE:
    _logger.info("WordPress/playground adapter configured")
else:
    _logger.debug("WordPress/playground adapter not configured")
