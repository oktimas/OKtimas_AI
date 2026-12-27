"""WordPress/gutenberg integration for OKTIMAS.

WordPress/gutenberg (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WordPress/gutenberg

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WORDPRESS_GUTENBERG_URL',)
_WORDPRESS_GUTENBERG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WORDPRESS_GUTENBERG_ENDPOINT = _val
        break
_WORDPRESS_GUTENBERG_AVAILABLE = bool(_WORDPRESS_GUTENBERG_ENDPOINT)
_WORDPRESS_GUTENBERG_IMPORT_ERROR = None if _WORDPRESS_GUTENBERG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WordPress/gutenberg adapter"
)


_logger = logging.getLogger("oktimas.wordpress_gutenberg")


def is_wordpress_gutenberg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WORDPRESS_GUTENBERG_AVAILABLE


def wordpress_gutenberg_memory_add(text: str, namespace: str = "wordpress_gutenberg") -> str:
    """Store a note in the OKTIMAS memory layer under the WordPress/gutenberg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wordpress_gutenberg_memory_search(query: str, namespace: str = "wordpress_gutenberg", k: int = 3) -> list:
    """Search OKTIMAS memory for WordPress/gutenberg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wordpress_gutenberg_get_info() -> dict:
    """Return WordPress/gutenberg integration info for discovery/registry."""
    return {
        "name": "WordPress/gutenberg",
        "repo": "https://github.com/WordPress/gutenberg",
        "license": "unverified",
        "kind": "adapter",
        "available": _WORDPRESS_GUTENBERG_AVAILABLE,
        "load_error": _WORDPRESS_GUTENBERG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wordpress_gutenberg_available",
            "wordpress_gutenberg_memory_add",
            "wordpress_gutenberg_memory_search",
        ],
    }


__all__ = [
    "is_wordpress_gutenberg_available",
    "wordpress_gutenberg_memory_add",
    "wordpress_gutenberg_memory_search",
    "wordpress_gutenberg_get_info",
]

if _WORDPRESS_GUTENBERG_AVAILABLE:
    _logger.info("WordPress/gutenberg adapter configured")
else:
    _logger.debug("WordPress/gutenberg adapter not configured")
