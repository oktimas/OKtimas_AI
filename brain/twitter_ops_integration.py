"""Twitter Ops integration for OKTIMAS.

Twitter Ops (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/twitter/twitter-operations-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TWITTER_OPS_URL',)
_TWITTER_OPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TWITTER_OPS_ENDPOINT = _val
        break
_TWITTER_OPS_AVAILABLE = bool(_TWITTER_OPS_ENDPOINT)
_TWITTER_OPS_IMPORT_ERROR = None if _TWITTER_OPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Twitter Ops adapter"
)


_logger = logging.getLogger("oktimas.twitter_ops")


def is_twitter_ops_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TWITTER_OPS_AVAILABLE


def twitter_ops_memory_add(text: str, namespace: str = "twitter_ops") -> str:
    """Store a note in the OKTIMAS memory layer under the Twitter Ops namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def twitter_ops_memory_search(query: str, namespace: str = "twitter_ops", k: int = 3) -> list:
    """Search OKTIMAS memory for Twitter Ops notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def twitter_ops_get_info() -> dict:
    """Return Twitter Ops integration info for discovery/registry."""
    return {
        "name": "Twitter Ops",
        "repo": "https://github.com/twitter/twitter-operations-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _TWITTER_OPS_AVAILABLE,
        "load_error": _TWITTER_OPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_twitter_ops_available",
            "twitter_ops_memory_add",
            "twitter_ops_memory_search",
        ],
    }


__all__ = [
    "is_twitter_ops_available",
    "twitter_ops_memory_add",
    "twitter_ops_memory_search",
    "twitter_ops_get_info",
]

if _TWITTER_OPS_AVAILABLE:
    _logger.info("Twitter Ops adapter configured")
else:
    _logger.debug("Twitter Ops adapter not configured")
