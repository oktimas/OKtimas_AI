"""LLaVA-VL/LLaVA-NeXT integration for OKTIMAS.

LLaVA-VL/LLaVA-NeXT (unverified) [1093] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LLaVA-VL/LLaVA-NeXT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LLAVA_NEXT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLAVA_NEXT_ENDPOINT = _val
        break
_LLAVA_NEXT_AVAILABLE = bool(_LLAVA_NEXT_ENDPOINT)
_LLAVA_NEXT_IMPORT_ERROR = None if _LLAVA_NEXT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLaVA-VL/LLaVA-NeXT adapter"
)


_logger = logging.getLogger("oktimas.llava_next")


def is_llava_next_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLAVA_NEXT_AVAILABLE


def llava_next_memory_add(text: str, namespace: str = "llava_next") -> str:
    """Store a note in the OKTIMAS memory layer under the LLaVA-VL/LLaVA-NeXT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llava_next_memory_search(query: str, namespace: str = "llava_next", k: int = 3) -> list:
    """Search OKTIMAS memory for LLaVA-VL/LLaVA-NeXT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llava_next_get_info() -> dict:
    """Return LLaVA-VL/LLaVA-NeXT integration info for discovery/registry."""
    return {
        "name": "LLaVA-VL/LLaVA-NeXT",
        "repo": "https://github.com/LLaVA-VL/LLaVA-NeXT",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLAVA_NEXT_AVAILABLE,
        "load_error": _LLAVA_NEXT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llava_next_available",
            "llava_next_memory_add",
            "llava_next_memory_search",
        ],
    }


__all__ = [
    "is_llava_next_available",
    "llava_next_memory_add",
    "llava_next_memory_search",
    "llava_next_get_info",
]

if _LLAVA_NEXT_AVAILABLE:
    _logger.info("LLaVA-VL/LLaVA-NeXT adapter configured")
else:
    _logger.debug("LLaVA-VL/LLaVA-NeXT adapter not configured")
