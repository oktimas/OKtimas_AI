"""llguidance integration for OKTIMAS.

llguidance (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/guidance-ai/llguidance

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLGUIDANCE_URL',)
_LLGUIDANCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLGUIDANCE_ENDPOINT = _val
        break
_LLGUIDANCE_AVAILABLE = bool(_LLGUIDANCE_ENDPOINT)
_LLGUIDANCE_IMPORT_ERROR = None if _LLGUIDANCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llguidance adapter"
)


_logger = logging.getLogger("oktimas.llguidance")


def is_llguidance_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLGUIDANCE_AVAILABLE


def llguidance_memory_add(text: str, namespace: str = "llguidance") -> str:
    """Store a note in the OKTIMAS memory layer under the llguidance namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llguidance_memory_search(query: str, namespace: str = "llguidance", k: int = 3) -> list:
    """Search OKTIMAS memory for llguidance notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llguidance_get_info() -> dict:
    """Return llguidance integration info for discovery/registry."""
    return {
        "name": "llguidance",
        "repo": "https://github.com/guidance-ai/llguidance",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLGUIDANCE_AVAILABLE,
        "load_error": _LLGUIDANCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llguidance_available",
            "llguidance_memory_add",
            "llguidance_memory_search",
        ],
    }


__all__ = [
    "is_llguidance_available",
    "llguidance_memory_add",
    "llguidance_memory_search",
    "llguidance_get_info",
]

if _LLGUIDANCE_AVAILABLE:
    _logger.info("llguidance adapter configured")
else:
    _logger.debug("llguidance adapter not configured")
