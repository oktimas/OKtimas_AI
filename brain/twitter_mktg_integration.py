"""Twitter Mktg integration for OKTIMAS.

Twitter Mktg (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rugvedp/twitter-marketing-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TWITTER_MKTG_URL',)
_TWITTER_MKTG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TWITTER_MKTG_ENDPOINT = _val
        break
_TWITTER_MKTG_AVAILABLE = bool(_TWITTER_MKTG_ENDPOINT)
_TWITTER_MKTG_IMPORT_ERROR = None if _TWITTER_MKTG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Twitter Mktg adapter"
)


_logger = logging.getLogger("oktimas.twitter_mktg")


def is_twitter_mktg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TWITTER_MKTG_AVAILABLE


def twitter_mktg_memory_add(text: str, namespace: str = "twitter_mktg") -> str:
    """Store a note in the OKTIMAS memory layer under the Twitter Mktg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def twitter_mktg_memory_search(query: str, namespace: str = "twitter_mktg", k: int = 3) -> list:
    """Search OKTIMAS memory for Twitter Mktg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def twitter_mktg_get_info() -> dict:
    """Return Twitter Mktg integration info for discovery/registry."""
    return {
        "name": "Twitter Mktg",
        "repo": "https://github.com/rugvedp/twitter-marketing-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _TWITTER_MKTG_AVAILABLE,
        "load_error": _TWITTER_MKTG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_twitter_mktg_available",
            "twitter_mktg_memory_add",
            "twitter_mktg_memory_search",
        ],
    }


__all__ = [
    "is_twitter_mktg_available",
    "twitter_mktg_memory_add",
    "twitter_mktg_memory_search",
    "twitter_mktg_get_info",
]

if _TWITTER_MKTG_AVAILABLE:
    _logger.info("Twitter Mktg adapter configured")
else:
    _logger.debug("Twitter Mktg adapter not configured")
