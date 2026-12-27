"""LinkedIn Sales integration for OKTIMAS.

LinkedIn Sales (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gacabartosz/linkedin-sales-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINKEDIN_SALES_URL',)
_LINKEDIN_SALES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINKEDIN_SALES_ENDPOINT = _val
        break
_LINKEDIN_SALES_AVAILABLE = bool(_LINKEDIN_SALES_ENDPOINT)
_LINKEDIN_SALES_IMPORT_ERROR = None if _LINKEDIN_SALES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LinkedIn Sales adapter"
)


_logger = logging.getLogger("oktimas.linkedin_sales")


def is_linkedin_sales_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINKEDIN_SALES_AVAILABLE


def linkedin_sales_memory_add(text: str, namespace: str = "linkedin_sales") -> str:
    """Store a note in the OKTIMAS memory layer under the LinkedIn Sales namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def linkedin_sales_memory_search(query: str, namespace: str = "linkedin_sales", k: int = 3) -> list:
    """Search OKTIMAS memory for LinkedIn Sales notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def linkedin_sales_get_info() -> dict:
    """Return LinkedIn Sales integration info for discovery/registry."""
    return {
        "name": "LinkedIn Sales",
        "repo": "https://github.com/gacabartosz/linkedin-sales-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINKEDIN_SALES_AVAILABLE,
        "load_error": _LINKEDIN_SALES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_linkedin_sales_available",
            "linkedin_sales_memory_add",
            "linkedin_sales_memory_search",
        ],
    }


__all__ = [
    "is_linkedin_sales_available",
    "linkedin_sales_memory_add",
    "linkedin_sales_memory_search",
    "linkedin_sales_get_info",
]

if _LINKEDIN_SALES_AVAILABLE:
    _logger.info("LinkedIn Sales adapter configured")
else:
    _logger.debug("LinkedIn Sales adapter not configured")
