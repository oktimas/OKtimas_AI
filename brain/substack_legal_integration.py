"""Substack Legal integration for OKTIMAS.

Substack Legal (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/peter-kahl/today-i-mailed-substack-inc-a-formal-legal-notice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUBSTACK_LEGAL_URL',)
_SUBSTACK_LEGAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUBSTACK_LEGAL_ENDPOINT = _val
        break
_SUBSTACK_LEGAL_AVAILABLE = bool(_SUBSTACK_LEGAL_ENDPOINT)
_SUBSTACK_LEGAL_IMPORT_ERROR = None if _SUBSTACK_LEGAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Substack Legal adapter"
)


_logger = logging.getLogger("oktimas.substack_legal")


def is_substack_legal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUBSTACK_LEGAL_AVAILABLE


def substack_legal_memory_add(text: str, namespace: str = "substack_legal") -> str:
    """Store a note in the OKTIMAS memory layer under the Substack Legal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def substack_legal_memory_search(query: str, namespace: str = "substack_legal", k: int = 3) -> list:
    """Search OKTIMAS memory for Substack Legal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def substack_legal_get_info() -> dict:
    """Return Substack Legal integration info for discovery/registry."""
    return {
        "name": "Substack Legal",
        "repo": "https://github.com/peter-kahl/today-i-mailed-substack-inc-a-formal-legal-notice",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUBSTACK_LEGAL_AVAILABLE,
        "load_error": _SUBSTACK_LEGAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_substack_legal_available",
            "substack_legal_memory_add",
            "substack_legal_memory_search",
        ],
    }


__all__ = [
    "is_substack_legal_available",
    "substack_legal_memory_add",
    "substack_legal_memory_search",
    "substack_legal_get_info",
]

if _SUBSTACK_LEGAL_AVAILABLE:
    _logger.info("Substack Legal adapter configured")
else:
    _logger.debug("Substack Legal adapter not configured")
