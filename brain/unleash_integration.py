"""Unleash integration for OKTIMAS.

Unleash (unverified) [736] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Unleash/unleash

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_UNLEASH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNLEASH_ENDPOINT = _val
        break
_UNLEASH_AVAILABLE = bool(_UNLEASH_ENDPOINT)
_UNLEASH_IMPORT_ERROR = None if _UNLEASH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Unleash adapter"
)


_logger = logging.getLogger("oktimas.unleash")


def is_unleash_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNLEASH_AVAILABLE


def unleash_memory_add(text: str, namespace: str = "unleash") -> str:
    """Store a note in the OKTIMAS memory layer under the Unleash namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unleash_memory_search(query: str, namespace: str = "unleash", k: int = 3) -> list:
    """Search OKTIMAS memory for Unleash notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unleash_get_info() -> dict:
    """Return Unleash integration info for discovery/registry."""
    return {
        "name": "Unleash",
        "repo": "https://github.com/Unleash/unleash",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNLEASH_AVAILABLE,
        "load_error": _UNLEASH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unleash_available",
            "unleash_memory_add",
            "unleash_memory_search",
        ],
    }


__all__ = [
    "is_unleash_available",
    "unleash_memory_add",
    "unleash_memory_search",
    "unleash_get_info",
]

if _UNLEASH_AVAILABLE:
    _logger.info("Unleash adapter configured")
else:
    _logger.debug("Unleash adapter not configured")
