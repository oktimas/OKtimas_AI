"""Promptify integration for OKTIMAS.

Promptify (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/promptslab/promptify

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROMPTIFY_URL',)
_PROMPTIFY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPTIFY_ENDPOINT = _val
        break
_PROMPTIFY_AVAILABLE = bool(_PROMPTIFY_ENDPOINT)
_PROMPTIFY_IMPORT_ERROR = None if _PROMPTIFY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Promptify adapter"
)


_logger = logging.getLogger("oktimas.promptify")


def is_promptify_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPTIFY_AVAILABLE


def promptify_memory_add(text: str, namespace: str = "promptify") -> str:
    """Store a note in the OKTIMAS memory layer under the Promptify namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def promptify_memory_search(query: str, namespace: str = "promptify", k: int = 3) -> list:
    """Search OKTIMAS memory for Promptify notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def promptify_get_info() -> dict:
    """Return Promptify integration info for discovery/registry."""
    return {
        "name": "Promptify",
        "repo": "https://github.com/promptslab/promptify",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPTIFY_AVAILABLE,
        "load_error": _PROMPTIFY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_promptify_available",
            "promptify_memory_add",
            "promptify_memory_search",
        ],
    }


__all__ = [
    "is_promptify_available",
    "promptify_memory_add",
    "promptify_memory_search",
    "promptify_get_info",
]

if _PROMPTIFY_AVAILABLE:
    _logger.info("Promptify adapter configured")
else:
    _logger.debug("Promptify adapter not configured")
