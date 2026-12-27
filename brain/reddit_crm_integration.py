"""Reddit CRM integration for OKTIMAS.

Reddit CRM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/reddit/reddit-crm-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REDDIT_CRM_URL',)
_REDDIT_CRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDDIT_CRM_ENDPOINT = _val
        break
_REDDIT_CRM_AVAILABLE = bool(_REDDIT_CRM_ENDPOINT)
_REDDIT_CRM_IMPORT_ERROR = None if _REDDIT_CRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Reddit CRM adapter"
)


_logger = logging.getLogger("oktimas.reddit_crm")


def is_reddit_crm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDDIT_CRM_AVAILABLE


def reddit_crm_memory_add(text: str, namespace: str = "reddit_crm") -> str:
    """Store a note in the OKTIMAS memory layer under the Reddit CRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reddit_crm_memory_search(query: str, namespace: str = "reddit_crm", k: int = 3) -> list:
    """Search OKTIMAS memory for Reddit CRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reddit_crm_get_info() -> dict:
    """Return Reddit CRM integration info for discovery/registry."""
    return {
        "name": "Reddit CRM",
        "repo": "https://github.com/reddit/reddit-crm-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _REDDIT_CRM_AVAILABLE,
        "load_error": _REDDIT_CRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reddit_crm_available",
            "reddit_crm_memory_add",
            "reddit_crm_memory_search",
        ],
    }


__all__ = [
    "is_reddit_crm_available",
    "reddit_crm_memory_add",
    "reddit_crm_memory_search",
    "reddit_crm_get_info",
]

if _REDDIT_CRM_AVAILABLE:
    _logger.info("Reddit CRM adapter configured")
else:
    _logger.debug("Reddit CRM adapter not configured")
