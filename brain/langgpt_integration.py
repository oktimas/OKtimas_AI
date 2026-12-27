"""LangGPT integration for OKTIMAS.

LangGPT (MIT) [B119] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EmbraceAGI/LangGPT

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGGPT_DIR',)
_LANGGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGGPT_ENDPOINT = _val
        break
_LANGGPT_AVAILABLE = bool(_LANGGPT_ENDPOINT)
_LANGGPT_IMPORT_ERROR = None if _LANGGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LangGPT adapter"
)


_logger = logging.getLogger("oktimas.langgpt")


def is_langgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGGPT_AVAILABLE


def langgpt_memory_add(text: str, namespace: str = "langgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the LangGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langgpt_memory_search(query: str, namespace: str = "langgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for LangGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langgpt_get_info() -> dict:
    """Return LangGPT integration info for discovery/registry."""
    return {
        "name": "LangGPT",
        "repo": "https://github.com/EmbraceAGI/LangGPT",
        "license": "MIT",
        "kind": "adapter",
        "available": _LANGGPT_AVAILABLE,
        "load_error": _LANGGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langgpt_available",
            "langgpt_memory_add",
            "langgpt_memory_search",
        ],
    }


__all__ = [
    "is_langgpt_available",
    "langgpt_memory_add",
    "langgpt_memory_search",
    "langgpt_get_info",
]

if _LANGGPT_AVAILABLE:
    _logger.info("LangGPT adapter configured")
else:
    _logger.debug("LangGPT adapter not configured")
