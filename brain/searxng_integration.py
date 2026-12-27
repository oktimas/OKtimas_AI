# File: brain/searxng_integration.py
"""SearXNG meta-search integration for OKTIMAS (API client, zero-install).

SearXNG is an AGPL-3.0 self-hostable meta-search engine. To respect the
license AND the 8GB RAM budget we do NOT vendor or run the engine locally;
we talk to public instances over their JSON API (client-only).

Public instance list: https://searx.space — the first reachable one wins.
No API key is needed. Nothing is copied from the SearXNG codebase.
"""

from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)

# Default public instances (fallback order). Override with SEARXNG_BASE_URL.
_DEFAULT_INSTANCES = [
    "https://searx.be",
    "https://search.bus-hit.me",
    "https://searx.tiekoetter.com",
    "https://baresearch.org",
    "https://searx.work",
]

_TIMEOUT = 10  # seconds per instance try


def _instances() -> list:
    base = os.environ.get("SEARXNG_BASE_URL")
    if base:
        return [base.rstrip("/")] + _DEFAULT_INSTANCES
    return list(_DEFAULT_INSTANCES)


def searxng_search(query: str, k: int = 5, categories: str = "general") -> list:
    """Meta-search via public SearXNG JSON API. Returns list of results.

    Each result: {title, url, snippet, engine}. Empty list on total failure
    (never raises — OKTIMAS keeps running).
    """
    import requests

    for base in _instances():
        try:
            resp = requests.get(
                f"{base}/search",
                params={"q": query, "format": "json", "categories": categories},
                timeout=_TIMEOUT,
                headers={"User-Agent": "OKTIMAS-Agent/1.0"},
            )
            if resp.status_code != 200:
                continue
            data = resp.json()
            results = []
            for item in data.get("results", [])[:k]:
                results.append(
                    {
                        "title": item.get("title", ""),
                        "url": item.get("url", ""),
                        "snippet": item.get("content", ""),
                        "engine": item.get("engine", ""),
                    }
                )
            if results:
                return results
        except Exception as exc:  # try next instance
            logger.debug("searxng instance %s failed: %s", base, exc)
            continue
    return []


def searxng_memory_add(text: str, namespace: str = "searxng") -> str:
    """Record a search action in OKTIMAS memory layer."""
    from brain import memory_layer as ml

    return ml.mem_add(text, ns=namespace)


def searxng_memory_search(query: str, namespace: str = "searxng", k: int = 3):
    """Search recorded search-actions in OKTIMAS memory layer."""
    from brain import memory_layer as ml

    return ml.mem_search(query, ns=namespace, k=k)


def is_searxng_available() -> bool:
    """True if requests is importable (client mode needs nothing else)."""
    try:
        import requests  # noqa: F401

        return True
    except ImportError:
        return False


def searxng_get_info() -> dict:
    """Return searxng integration info for discovery/registry."""
    return {
        "name": "Searxng",
        "url": "https://github.com/searxng/searxng",
        "available": is_searxng_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("searxng_") and callable(globals()[n])
        ),
    }
