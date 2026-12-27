"""masakhane-io/masakhane-news integration for OKTIMAS.

masakhane-io/masakhane-news (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/masakhane-io/masakhane-news

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MASAKHANE_IO_MASAKHANE_NEWS_URL',)
_MASAKHANE_IO_MASAKHANE_NEWS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MASAKHANE_IO_MASAKHANE_NEWS_ENDPOINT = _val
        break
_MASAKHANE_IO_MASAKHANE_NEWS_AVAILABLE = bool(_MASAKHANE_IO_MASAKHANE_NEWS_ENDPOINT)
_MASAKHANE_IO_MASAKHANE_NEWS_IMPORT_ERROR = None if _MASAKHANE_IO_MASAKHANE_NEWS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the masakhane-io/masakhane-news adapter"
)


_logger = logging.getLogger("oktimas.masakhane_io_masakhane_news")


def is_masakhane_io_masakhane_news_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MASAKHANE_IO_MASAKHANE_NEWS_AVAILABLE


def masakhane_io_masakhane_news_memory_add(text: str, namespace: str = "masakhane_io_masakhane_news") -> str:
    """Store a note in the OKTIMAS memory layer under the masakhane-io/masakhane-news namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def masakhane_io_masakhane_news_memory_search(query: str, namespace: str = "masakhane_io_masakhane_news", k: int = 3) -> list:
    """Search OKTIMAS memory for masakhane-io/masakhane-news notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def masakhane_io_masakhane_news_get_info() -> dict:
    """Return masakhane-io/masakhane-news integration info for discovery/registry."""
    return {
        "name": "masakhane-io/masakhane-news",
        "repo": "https://github.com/masakhane-io/masakhane-news",
        "license": "unverified",
        "kind": "adapter",
        "available": _MASAKHANE_IO_MASAKHANE_NEWS_AVAILABLE,
        "load_error": _MASAKHANE_IO_MASAKHANE_NEWS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_masakhane_io_masakhane_news_available",
            "masakhane_io_masakhane_news_memory_add",
            "masakhane_io_masakhane_news_memory_search",
        ],
    }


__all__ = [
    "is_masakhane_io_masakhane_news_available",
    "masakhane_io_masakhane_news_memory_add",
    "masakhane_io_masakhane_news_memory_search",
    "masakhane_io_masakhane_news_get_info",
]

if _MASAKHANE_IO_MASAKHANE_NEWS_AVAILABLE:
    _logger.info("masakhane-io/masakhane-news adapter configured")
else:
    _logger.debug("masakhane-io/masakhane-news adapter not configured")
