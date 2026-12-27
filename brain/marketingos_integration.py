"""MarketingOS integration for OKTIMAS.

MarketingOS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shreyvaughn/MarketingOS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MARKETINGOS_URL',)
_MARKETINGOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARKETINGOS_ENDPOINT = _val
        break
_MARKETINGOS_AVAILABLE = bool(_MARKETINGOS_ENDPOINT)
_MARKETINGOS_IMPORT_ERROR = None if _MARKETINGOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MarketingOS adapter"
)


_logger = logging.getLogger("oktimas.marketingos")


def is_marketingos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARKETINGOS_AVAILABLE


def marketingos_memory_add(text: str, namespace: str = "marketingos") -> str:
    """Store a note in the OKTIMAS memory layer under the MarketingOS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marketingos_memory_search(query: str, namespace: str = "marketingos", k: int = 3) -> list:
    """Search OKTIMAS memory for MarketingOS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marketingos_get_info() -> dict:
    """Return MarketingOS integration info for discovery/registry."""
    return {
        "name": "MarketingOS",
        "repo": "https://github.com/shreyvaughn/MarketingOS",
        "license": "unverified",
        "kind": "adapter",
        "available": _MARKETINGOS_AVAILABLE,
        "load_error": _MARKETINGOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marketingos_available",
            "marketingos_memory_add",
            "marketingos_memory_search",
        ],
    }


__all__ = [
    "is_marketingos_available",
    "marketingos_memory_add",
    "marketingos_memory_search",
    "marketingos_get_info",
]

if _MARKETINGOS_AVAILABLE:
    _logger.info("MarketingOS adapter configured")
else:
    _logger.debug("MarketingOS adapter not configured")
