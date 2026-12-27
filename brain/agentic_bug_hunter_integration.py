"""Agentic-Bug-Hunter integration for OKTIMAS.

Agentic-Bug-Hunter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/awarexone/agentic-bug-hunter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTIC_BUG_HUNTER_URL',)
_AGENTIC_BUG_HUNTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTIC_BUG_HUNTER_ENDPOINT = _val
        break
_AGENTIC_BUG_HUNTER_AVAILABLE = bool(_AGENTIC_BUG_HUNTER_ENDPOINT)
_AGENTIC_BUG_HUNTER_IMPORT_ERROR = None if _AGENTIC_BUG_HUNTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agentic-Bug-Hunter adapter"
)


_logger = logging.getLogger("oktimas.agentic_bug_hunter")


def is_agentic_bug_hunter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTIC_BUG_HUNTER_AVAILABLE


def agentic_bug_hunter_memory_add(text: str, namespace: str = "agentic_bug_hunter") -> str:
    """Store a note in the OKTIMAS memory layer under the Agentic-Bug-Hunter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentic_bug_hunter_memory_search(query: str, namespace: str = "agentic_bug_hunter", k: int = 3) -> list:
    """Search OKTIMAS memory for Agentic-Bug-Hunter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentic_bug_hunter_get_info() -> dict:
    """Return Agentic-Bug-Hunter integration info for discovery/registry."""
    return {
        "name": "Agentic-Bug-Hunter",
        "repo": "https://github.com/awarexone/agentic-bug-hunter",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTIC_BUG_HUNTER_AVAILABLE,
        "load_error": _AGENTIC_BUG_HUNTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentic_bug_hunter_available",
            "agentic_bug_hunter_memory_add",
            "agentic_bug_hunter_memory_search",
        ],
    }


__all__ = [
    "is_agentic_bug_hunter_available",
    "agentic_bug_hunter_memory_add",
    "agentic_bug_hunter_memory_search",
    "agentic_bug_hunter_get_info",
]

if _AGENTIC_BUG_HUNTER_AVAILABLE:
    _logger.info("Agentic-Bug-Hunter adapter configured")
else:
    _logger.debug("Agentic-Bug-Hunter adapter not configured")
