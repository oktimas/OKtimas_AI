"""Promptulate integration for OKTIMAS.

Promptulate (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/undertone0809/promptulate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROMPTULATE_URL',)
_PROMPTULATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPTULATE_ENDPOINT = _val
        break
_PROMPTULATE_AVAILABLE = bool(_PROMPTULATE_ENDPOINT)
_PROMPTULATE_IMPORT_ERROR = None if _PROMPTULATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Promptulate adapter"
)


_logger = logging.getLogger("oktimas.promptulate")


def is_promptulate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPTULATE_AVAILABLE


def promptulate_memory_add(text: str, namespace: str = "promptulate") -> str:
    """Store a note in the OKTIMAS memory layer under the Promptulate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def promptulate_memory_search(query: str, namespace: str = "promptulate", k: int = 3) -> list:
    """Search OKTIMAS memory for Promptulate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def promptulate_get_info() -> dict:
    """Return Promptulate integration info for discovery/registry."""
    return {
        "name": "Promptulate",
        "repo": "https://github.com/undertone0809/promptulate",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPTULATE_AVAILABLE,
        "load_error": _PROMPTULATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_promptulate_available",
            "promptulate_memory_add",
            "promptulate_memory_search",
        ],
    }


__all__ = [
    "is_promptulate_available",
    "promptulate_memory_add",
    "promptulate_memory_search",
    "promptulate_get_info",
]

if _PROMPTULATE_AVAILABLE:
    _logger.info("Promptulate adapter configured")
else:
    _logger.debug("Promptulate adapter not configured")
