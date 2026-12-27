"""Financial-API integration for OKTIMAS.

Financial-API (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hithink-tech-org/financial-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FINANCIAL_API_URL',)
_FINANCIAL_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FINANCIAL_API_ENDPOINT = _val
        break
_FINANCIAL_API_AVAILABLE = bool(_FINANCIAL_API_ENDPOINT)
_FINANCIAL_API_IMPORT_ERROR = None if _FINANCIAL_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Financial-API adapter"
)


_logger = logging.getLogger("oktimas.financial_api")


def is_financial_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FINANCIAL_API_AVAILABLE


def financial_api_memory_add(text: str, namespace: str = "financial_api") -> str:
    """Store a note in the OKTIMAS memory layer under the Financial-API namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def financial_api_memory_search(query: str, namespace: str = "financial_api", k: int = 3) -> list:
    """Search OKTIMAS memory for Financial-API notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def financial_api_get_info() -> dict:
    """Return Financial-API integration info for discovery/registry."""
    return {
        "name": "Financial-API",
        "repo": "https://github.com/hithink-tech-org/financial-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _FINANCIAL_API_AVAILABLE,
        "load_error": _FINANCIAL_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_financial_api_available",
            "financial_api_memory_add",
            "financial_api_memory_search",
        ],
    }


__all__ = [
    "is_financial_api_available",
    "financial_api_memory_add",
    "financial_api_memory_search",
    "financial_api_get_info",
]

if _FINANCIAL_API_AVAILABLE:
    _logger.info("Financial-API adapter configured")
else:
    _logger.debug("Financial-API adapter not configured")
