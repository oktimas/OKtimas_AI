"""flowgram.ai integration for OKTIMAS.

flowgram.ai (MIT) [50] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytedance/flowgram.ai

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLOWGRAM_AI_URL',)
_FLOWGRAM_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLOWGRAM_AI_ENDPOINT = _val
        break
_FLOWGRAM_AI_AVAILABLE = bool(_FLOWGRAM_AI_ENDPOINT)
_FLOWGRAM_AI_IMPORT_ERROR = None if _FLOWGRAM_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the flowgram.ai adapter"
)


_logger = logging.getLogger("oktimas.flowgram_ai")


def is_flowgram_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLOWGRAM_AI_AVAILABLE


def flowgram_ai_memory_add(text: str, namespace: str = "flowgram_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the flowgram.ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flowgram_ai_memory_search(query: str, namespace: str = "flowgram_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for flowgram.ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flowgram_ai_get_info() -> dict:
    """Return flowgram.ai integration info for discovery/registry."""
    return {
        "name": "flowgram.ai",
        "repo": "https://github.com/bytedance/flowgram.ai",
        "license": "MIT",
        "kind": "adapter",
        "available": _FLOWGRAM_AI_AVAILABLE,
        "load_error": _FLOWGRAM_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flowgram_ai_available",
            "flowgram_ai_memory_add",
            "flowgram_ai_memory_search",
        ],
    }


__all__ = [
    "is_flowgram_ai_available",
    "flowgram_ai_memory_add",
    "flowgram_ai_memory_search",
    "flowgram_ai_get_info",
]

if _FLOWGRAM_AI_AVAILABLE:
    _logger.info("flowgram.ai adapter configured")
else:
    _logger.debug("flowgram.ai adapter not configured")
