"""WordPress integration for OKTIMAS.

WordPress (unverified) [755] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WordPress/WordPress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WORDPRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WORDPRESS_ENDPOINT = _val
        break
_WORDPRESS_AVAILABLE = bool(_WORDPRESS_ENDPOINT)
_WORDPRESS_IMPORT_ERROR = None if _WORDPRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WordPress adapter"
)


_logger = logging.getLogger("oktimas.wordpress")


def is_wordpress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WORDPRESS_AVAILABLE


def wordpress_memory_add(text: str, namespace: str = "wordpress") -> str:
    """Store a note in the OKTIMAS memory layer under the WordPress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wordpress_memory_search(query: str, namespace: str = "wordpress", k: int = 3) -> list:
    """Search OKTIMAS memory for WordPress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wordpress_get_info() -> dict:
    """Return WordPress integration info for discovery/registry."""
    return {
        "name": "WordPress",
        "repo": "https://github.com/WordPress/WordPress",
        "license": "unverified",
        "kind": "adapter",
        "available": _WORDPRESS_AVAILABLE,
        "load_error": _WORDPRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wordpress_available",
            "wordpress_memory_add",
            "wordpress_memory_search",
        ],
    }


__all__ = [
    "is_wordpress_available",
    "wordpress_memory_add",
    "wordpress_memory_search",
    "wordpress_get_info",
]

if _WORDPRESS_AVAILABLE:
    _logger.info("WordPress adapter configured")
else:
    _logger.debug("WordPress adapter not configured")
