"""Substack Ads integration for OKTIMAS.

Substack Ads (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/substack/substack-ads-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUBSTACK_ADS_URL',)
_SUBSTACK_ADS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUBSTACK_ADS_ENDPOINT = _val
        break
_SUBSTACK_ADS_AVAILABLE = bool(_SUBSTACK_ADS_ENDPOINT)
_SUBSTACK_ADS_IMPORT_ERROR = None if _SUBSTACK_ADS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Substack Ads adapter"
)


_logger = logging.getLogger("oktimas.substack_ads")


def is_substack_ads_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUBSTACK_ADS_AVAILABLE


def substack_ads_memory_add(text: str, namespace: str = "substack_ads") -> str:
    """Store a note in the OKTIMAS memory layer under the Substack Ads namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def substack_ads_memory_search(query: str, namespace: str = "substack_ads", k: int = 3) -> list:
    """Search OKTIMAS memory for Substack Ads notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def substack_ads_get_info() -> dict:
    """Return Substack Ads integration info for discovery/registry."""
    return {
        "name": "Substack Ads",
        "repo": "https://github.com/substack/substack-ads-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUBSTACK_ADS_AVAILABLE,
        "load_error": _SUBSTACK_ADS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_substack_ads_available",
            "substack_ads_memory_add",
            "substack_ads_memory_search",
        ],
    }


__all__ = [
    "is_substack_ads_available",
    "substack_ads_memory_add",
    "substack_ads_memory_search",
    "substack_ads_get_info",
]

if _SUBSTACK_ADS_AVAILABLE:
    _logger.info("Substack Ads adapter configured")
else:
    _logger.debug("Substack Ads adapter not configured")
