"""Amazon Legal integration for OKTIMAS.

Amazon Legal (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/leobslino/mineracao_amazonia_legal

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMAZON_LEGAL_URL',)
_AMAZON_LEGAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMAZON_LEGAL_ENDPOINT = _val
        break
_AMAZON_LEGAL_AVAILABLE = bool(_AMAZON_LEGAL_ENDPOINT)
_AMAZON_LEGAL_IMPORT_ERROR = None if _AMAZON_LEGAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Amazon Legal adapter"
)


_logger = logging.getLogger("oktimas.amazon_legal")


def is_amazon_legal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMAZON_LEGAL_AVAILABLE


def amazon_legal_memory_add(text: str, namespace: str = "amazon_legal") -> str:
    """Store a note in the OKTIMAS memory layer under the Amazon Legal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amazon_legal_memory_search(query: str, namespace: str = "amazon_legal", k: int = 3) -> list:
    """Search OKTIMAS memory for Amazon Legal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amazon_legal_get_info() -> dict:
    """Return Amazon Legal integration info for discovery/registry."""
    return {
        "name": "Amazon Legal",
        "repo": "https://github.com/leobslino/mineracao_amazonia_legal",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMAZON_LEGAL_AVAILABLE,
        "load_error": _AMAZON_LEGAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amazon_legal_available",
            "amazon_legal_memory_add",
            "amazon_legal_memory_search",
        ],
    }


__all__ = [
    "is_amazon_legal_available",
    "amazon_legal_memory_add",
    "amazon_legal_memory_search",
    "amazon_legal_get_info",
]

if _AMAZON_LEGAL_AVAILABLE:
    _logger.info("Amazon Legal adapter configured")
else:
    _logger.debug("Amazon Legal adapter not configured")
