"""aliasaria/scrumblr integration for OKTIMAS.

aliasaria/scrumblr (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aliasaria/scrumblr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALIASARIA_SCRUMBLR_URL',)
_ALIASARIA_SCRUMBLR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALIASARIA_SCRUMBLR_ENDPOINT = _val
        break
_ALIASARIA_SCRUMBLR_AVAILABLE = bool(_ALIASARIA_SCRUMBLR_ENDPOINT)
_ALIASARIA_SCRUMBLR_IMPORT_ERROR = None if _ALIASARIA_SCRUMBLR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the aliasaria/scrumblr adapter"
)


_logger = logging.getLogger("oktimas.aliasaria_scrumblr")


def is_aliasaria_scrumblr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALIASARIA_SCRUMBLR_AVAILABLE


def aliasaria_scrumblr_memory_add(text: str, namespace: str = "aliasaria_scrumblr") -> str:
    """Store a note in the OKTIMAS memory layer under the aliasaria/scrumblr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aliasaria_scrumblr_memory_search(query: str, namespace: str = "aliasaria_scrumblr", k: int = 3) -> list:
    """Search OKTIMAS memory for aliasaria/scrumblr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aliasaria_scrumblr_get_info() -> dict:
    """Return aliasaria/scrumblr integration info for discovery/registry."""
    return {
        "name": "aliasaria/scrumblr",
        "repo": "https://github.com/aliasaria/scrumblr",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALIASARIA_SCRUMBLR_AVAILABLE,
        "load_error": _ALIASARIA_SCRUMBLR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aliasaria_scrumblr_available",
            "aliasaria_scrumblr_memory_add",
            "aliasaria_scrumblr_memory_search",
        ],
    }


__all__ = [
    "is_aliasaria_scrumblr_available",
    "aliasaria_scrumblr_memory_add",
    "aliasaria_scrumblr_memory_search",
    "aliasaria_scrumblr_get_info",
]

if _ALIASARIA_SCRUMBLR_AVAILABLE:
    _logger.info("aliasaria/scrumblr adapter configured")
else:
    _logger.debug("aliasaria/scrumblr adapter not configured")
