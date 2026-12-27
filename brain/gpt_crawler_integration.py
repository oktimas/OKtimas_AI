"""gpt-crawler integration for OKTIMAS.

gpt-crawler (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BuilderIO/gpt-crawler

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPT_CRAWLER_URL',)
_GPT_CRAWLER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPT_CRAWLER_ENDPOINT = _val
        break
_GPT_CRAWLER_AVAILABLE = bool(_GPT_CRAWLER_ENDPOINT)
_GPT_CRAWLER_IMPORT_ERROR = None if _GPT_CRAWLER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gpt-crawler adapter"
)


_logger = logging.getLogger("oktimas.gpt_crawler")


def is_gpt_crawler_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPT_CRAWLER_AVAILABLE


def gpt_crawler_memory_add(text: str, namespace: str = "gpt_crawler") -> str:
    """Store a note in the OKTIMAS memory layer under the gpt-crawler namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt_crawler_memory_search(query: str, namespace: str = "gpt_crawler", k: int = 3) -> list:
    """Search OKTIMAS memory for gpt-crawler notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpt_crawler_get_info() -> dict:
    """Return gpt-crawler integration info for discovery/registry."""
    return {
        "name": "gpt-crawler",
        "repo": "https://github.com/BuilderIO/gpt-crawler",
        "license": "unverified",
        "kind": "adapter",
        "available": _GPT_CRAWLER_AVAILABLE,
        "load_error": _GPT_CRAWLER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gpt_crawler_available",
            "gpt_crawler_memory_add",
            "gpt_crawler_memory_search",
        ],
    }


__all__ = [
    "is_gpt_crawler_available",
    "gpt_crawler_memory_add",
    "gpt_crawler_memory_search",
    "gpt_crawler_get_info",
]

if _GPT_CRAWLER_AVAILABLE:
    _logger.info("gpt-crawler adapter configured")
else:
    _logger.debug("gpt-crawler adapter not configured")
