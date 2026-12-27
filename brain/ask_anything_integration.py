"""Ask-Anything integration for OKTIMAS.

Ask-Anything (unverified) [88] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenGVLab/Ask-Anything

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASK_ANYTHING_URL',)
_ASK_ANYTHING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASK_ANYTHING_ENDPOINT = _val
        break
_ASK_ANYTHING_AVAILABLE = bool(_ASK_ANYTHING_ENDPOINT)
_ASK_ANYTHING_IMPORT_ERROR = None if _ASK_ANYTHING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ask-Anything adapter"
)


_logger = logging.getLogger("oktimas.ask_anything")


def is_ask_anything_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASK_ANYTHING_AVAILABLE


def ask_anything_memory_add(text: str, namespace: str = "ask_anything") -> str:
    """Store a note in the OKTIMAS memory layer under the Ask-Anything namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ask_anything_memory_search(query: str, namespace: str = "ask_anything", k: int = 3) -> list:
    """Search OKTIMAS memory for Ask-Anything notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ask_anything_get_info() -> dict:
    """Return Ask-Anything integration info for discovery/registry."""
    return {
        "name": "Ask-Anything",
        "repo": "https://github.com/OpenGVLab/Ask-Anything",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASK_ANYTHING_AVAILABLE,
        "load_error": _ASK_ANYTHING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ask_anything_available",
            "ask_anything_memory_add",
            "ask_anything_memory_search",
        ],
    }


__all__ = [
    "is_ask_anything_available",
    "ask_anything_memory_add",
    "ask_anything_memory_search",
    "ask_anything_get_info",
]

if _ASK_ANYTHING_AVAILABLE:
    _logger.info("Ask-Anything adapter configured")
else:
    _logger.debug("Ask-Anything adapter not configured")
