"""Google Finance integration for OKTIMAS.

Google Finance (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/woodstock-tokyo/google-finance-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOGLE_FINANCE_URL',)
_GOOGLE_FINANCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOGLE_FINANCE_ENDPOINT = _val
        break
_GOOGLE_FINANCE_AVAILABLE = bool(_GOOGLE_FINANCE_ENDPOINT)
_GOOGLE_FINANCE_IMPORT_ERROR = None if _GOOGLE_FINANCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Google Finance adapter"
)


_logger = logging.getLogger("oktimas.google_finance")


def is_google_finance_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOGLE_FINANCE_AVAILABLE


def google_finance_memory_add(text: str, namespace: str = "google_finance") -> str:
    """Store a note in the OKTIMAS memory layer under the Google Finance namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_finance_memory_search(query: str, namespace: str = "google_finance", k: int = 3) -> list:
    """Search OKTIMAS memory for Google Finance notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def google_finance_get_info() -> dict:
    """Return Google Finance integration info for discovery/registry."""
    return {
        "name": "Google Finance",
        "repo": "https://github.com/woodstock-tokyo/google-finance-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOOGLE_FINANCE_AVAILABLE,
        "load_error": _GOOGLE_FINANCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_google_finance_available",
            "google_finance_memory_add",
            "google_finance_memory_search",
        ],
    }


__all__ = [
    "is_google_finance_available",
    "google_finance_memory_add",
    "google_finance_memory_search",
    "google_finance_get_info",
]

if _GOOGLE_FINANCE_AVAILABLE:
    _logger.info("Google Finance adapter configured")
else:
    _logger.debug("Google Finance adapter not configured")
