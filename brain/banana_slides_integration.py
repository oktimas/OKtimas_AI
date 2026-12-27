"""banana-slides integration for OKTIMAS.

banana-slides (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Anionex/banana-slides

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BANANA_SLIDES_URL',)
_BANANA_SLIDES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BANANA_SLIDES_ENDPOINT = _val
        break
_BANANA_SLIDES_AVAILABLE = bool(_BANANA_SLIDES_ENDPOINT)
_BANANA_SLIDES_IMPORT_ERROR = None if _BANANA_SLIDES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the banana-slides adapter"
)


_logger = logging.getLogger("oktimas.banana_slides")


def is_banana_slides_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BANANA_SLIDES_AVAILABLE


def banana_slides_memory_add(text: str, namespace: str = "banana_slides") -> str:
    """Store a note in the OKTIMAS memory layer under the banana-slides namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def banana_slides_memory_search(query: str, namespace: str = "banana_slides", k: int = 3) -> list:
    """Search OKTIMAS memory for banana-slides notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def banana_slides_get_info() -> dict:
    """Return banana-slides integration info for discovery/registry."""
    return {
        "name": "banana-slides",
        "repo": "https://github.com/Anionex/banana-slides",
        "license": "unverified",
        "kind": "adapter",
        "available": _BANANA_SLIDES_AVAILABLE,
        "load_error": _BANANA_SLIDES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_banana_slides_available",
            "banana_slides_memory_add",
            "banana_slides_memory_search",
        ],
    }


__all__ = [
    "is_banana_slides_available",
    "banana_slides_memory_add",
    "banana_slides_memory_search",
    "banana_slides_get_info",
]

if _BANANA_SLIDES_AVAILABLE:
    _logger.info("banana-slides adapter configured")
else:
    _logger.debug("banana-slides adapter not configured")
