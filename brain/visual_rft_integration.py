"""Visual-RFT integration for OKTIMAS.

Visual-RFT (unverified) [106] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Liuziyu77/Visual-RFT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VISUAL_RFT_URL',)
_VISUAL_RFT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VISUAL_RFT_ENDPOINT = _val
        break
_VISUAL_RFT_AVAILABLE = bool(_VISUAL_RFT_ENDPOINT)
_VISUAL_RFT_IMPORT_ERROR = None if _VISUAL_RFT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Visual-RFT adapter"
)


_logger = logging.getLogger("oktimas.visual_rft")


def is_visual_rft_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VISUAL_RFT_AVAILABLE


def visual_rft_memory_add(text: str, namespace: str = "visual_rft") -> str:
    """Store a note in the OKTIMAS memory layer under the Visual-RFT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def visual_rft_memory_search(query: str, namespace: str = "visual_rft", k: int = 3) -> list:
    """Search OKTIMAS memory for Visual-RFT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def visual_rft_get_info() -> dict:
    """Return Visual-RFT integration info for discovery/registry."""
    return {
        "name": "Visual-RFT",
        "repo": "https://github.com/Liuziyu77/Visual-RFT",
        "license": "unverified",
        "kind": "adapter",
        "available": _VISUAL_RFT_AVAILABLE,
        "load_error": _VISUAL_RFT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_visual_rft_available",
            "visual_rft_memory_add",
            "visual_rft_memory_search",
        ],
    }


__all__ = [
    "is_visual_rft_available",
    "visual_rft_memory_add",
    "visual_rft_memory_search",
    "visual_rft_get_info",
]

if _VISUAL_RFT_AVAILABLE:
    _logger.info("Visual-RFT adapter configured")
else:
    _logger.debug("Visual-RFT adapter not configured")
