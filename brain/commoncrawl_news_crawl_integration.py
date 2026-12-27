"""commoncrawl/news-crawl integration for OKTIMAS.

commoncrawl/news-crawl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/commoncrawl/news-crawl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMMONCRAWL_NEWS_CRAWL_URL',)
_COMMONCRAWL_NEWS_CRAWL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMMONCRAWL_NEWS_CRAWL_ENDPOINT = _val
        break
_COMMONCRAWL_NEWS_CRAWL_AVAILABLE = bool(_COMMONCRAWL_NEWS_CRAWL_ENDPOINT)
_COMMONCRAWL_NEWS_CRAWL_IMPORT_ERROR = None if _COMMONCRAWL_NEWS_CRAWL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the commoncrawl/news-crawl adapter"
)


_logger = logging.getLogger("oktimas.commoncrawl_news_crawl")


def is_commoncrawl_news_crawl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMMONCRAWL_NEWS_CRAWL_AVAILABLE


def commoncrawl_news_crawl_memory_add(text: str, namespace: str = "commoncrawl_news_crawl") -> str:
    """Store a note in the OKTIMAS memory layer under the commoncrawl/news-crawl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def commoncrawl_news_crawl_memory_search(query: str, namespace: str = "commoncrawl_news_crawl", k: int = 3) -> list:
    """Search OKTIMAS memory for commoncrawl/news-crawl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def commoncrawl_news_crawl_get_info() -> dict:
    """Return commoncrawl/news-crawl integration info for discovery/registry."""
    return {
        "name": "commoncrawl/news-crawl",
        "repo": "https://github.com/commoncrawl/news-crawl",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMMONCRAWL_NEWS_CRAWL_AVAILABLE,
        "load_error": _COMMONCRAWL_NEWS_CRAWL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_commoncrawl_news_crawl_available",
            "commoncrawl_news_crawl_memory_add",
            "commoncrawl_news_crawl_memory_search",
        ],
    }


__all__ = [
    "is_commoncrawl_news_crawl_available",
    "commoncrawl_news_crawl_memory_add",
    "commoncrawl_news_crawl_memory_search",
    "commoncrawl_news_crawl_get_info",
]

if _COMMONCRAWL_NEWS_CRAWL_AVAILABLE:
    _logger.info("commoncrawl/news-crawl adapter configured")
else:
    _logger.debug("commoncrawl/news-crawl adapter not configured")
