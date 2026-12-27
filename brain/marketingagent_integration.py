"""MarketingAgent integration for OKTIMAS.

MarketingAgent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shraddhakhadka/MarketingAgent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MARKETINGAGENT_URL',)
_MARKETINGAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARKETINGAGENT_ENDPOINT = _val
        break
_MARKETINGAGENT_AVAILABLE = bool(_MARKETINGAGENT_ENDPOINT)
_MARKETINGAGENT_IMPORT_ERROR = None if _MARKETINGAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MarketingAgent adapter"
)


_logger = logging.getLogger("oktimas.marketingagent")


def is_marketingagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARKETINGAGENT_AVAILABLE


def marketingagent_memory_add(text: str, namespace: str = "marketingagent") -> str:
    """Store a note in the OKTIMAS memory layer under the MarketingAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marketingagent_memory_search(query: str, namespace: str = "marketingagent", k: int = 3) -> list:
    """Search OKTIMAS memory for MarketingAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marketingagent_get_info() -> dict:
    """Return MarketingAgent integration info for discovery/registry."""
    return {
        "name": "MarketingAgent",
        "repo": "https://github.com/shraddhakhadka/MarketingAgent",
        "license": "unverified",
        "kind": "adapter",
        "available": _MARKETINGAGENT_AVAILABLE,
        "load_error": _MARKETINGAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marketingagent_available",
            "marketingagent_memory_add",
            "marketingagent_memory_search",
        ],
    }


__all__ = [
    "is_marketingagent_available",
    "marketingagent_memory_add",
    "marketingagent_memory_search",
    "marketingagent_get_info",
]

if _MARKETINGAGENT_AVAILABLE:
    _logger.info("MarketingAgent adapter configured")
else:
    _logger.debug("MarketingAgent adapter not configured")
