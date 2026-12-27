"""Bark integration for OKTIMAS.

Bark (unverified) [706] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/suno-ai/bark

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BARK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BARK_ENDPOINT = _val
        break
_BARK_AVAILABLE = bool(_BARK_ENDPOINT)
_BARK_IMPORT_ERROR = None if _BARK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bark adapter"
)


_logger = logging.getLogger("oktimas.bark")


def is_bark_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BARK_AVAILABLE


def bark_memory_add(text: str, namespace: str = "bark") -> str:
    """Store a note in the OKTIMAS memory layer under the Bark namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bark_memory_search(query: str, namespace: str = "bark", k: int = 3) -> list:
    """Search OKTIMAS memory for Bark notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bark_get_info() -> dict:
    """Return Bark integration info for discovery/registry."""
    return {
        "name": "Bark",
        "repo": "https://github.com/suno-ai/bark",
        "license": "unverified",
        "kind": "adapter",
        "available": _BARK_AVAILABLE,
        "load_error": _BARK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bark_available",
            "bark_memory_add",
            "bark_memory_search",
        ],
    }


__all__ = [
    "is_bark_available",
    "bark_memory_add",
    "bark_memory_search",
    "bark_get_info",
]

if _BARK_AVAILABLE:
    _logger.info("Bark adapter configured")
else:
    _logger.debug("Bark adapter not configured")
