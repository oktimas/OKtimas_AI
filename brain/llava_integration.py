"""LLaVA integration for OKTIMAS.

LLaVA (unverified) [907] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/haotian-liu/LLaVA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LLAVA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLAVA_ENDPOINT = _val
        break
_LLAVA_AVAILABLE = bool(_LLAVA_ENDPOINT)
_LLAVA_IMPORT_ERROR = None if _LLAVA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLaVA adapter"
)


_logger = logging.getLogger("oktimas.llava")


def is_llava_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLAVA_AVAILABLE


def llava_memory_add(text: str, namespace: str = "llava") -> str:
    """Store a note in the OKTIMAS memory layer under the LLaVA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llava_memory_search(query: str, namespace: str = "llava", k: int = 3) -> list:
    """Search OKTIMAS memory for LLaVA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llava_get_info() -> dict:
    """Return LLaVA integration info for discovery/registry."""
    return {
        "name": "LLaVA",
        "repo": "https://github.com/haotian-liu/LLaVA",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLAVA_AVAILABLE,
        "load_error": _LLAVA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llava_available",
            "llava_memory_add",
            "llava_memory_search",
        ],
    }


__all__ = [
    "is_llava_available",
    "llava_memory_add",
    "llava_memory_search",
    "llava_get_info",
]

if _LLAVA_AVAILABLE:
    _logger.info("LLaVA adapter configured")
else:
    _logger.debug("LLaVA adapter not configured")
