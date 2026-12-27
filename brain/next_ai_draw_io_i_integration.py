"""next-ai-draw-io integration for OKTIMAS.

next-ai-draw-io (Apache-2.0) [32] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DayuanJiang/next-ai-draw-io

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEXT_AI_DRAW_IO_I_URL',)
_NEXT_AI_DRAW_IO_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXT_AI_DRAW_IO_I_ENDPOINT = _val
        break
_NEXT_AI_DRAW_IO_I_AVAILABLE = bool(_NEXT_AI_DRAW_IO_I_ENDPOINT)
_NEXT_AI_DRAW_IO_I_IMPORT_ERROR = None if _NEXT_AI_DRAW_IO_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the next-ai-draw-io adapter"
)


_logger = logging.getLogger("oktimas.next_ai_draw_io_i")


def is_next_ai_draw_io_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXT_AI_DRAW_IO_I_AVAILABLE


def next_ai_draw_io_i_memory_add(text: str, namespace: str = "next_ai_draw_io_i") -> str:
    """Store a note in the OKTIMAS memory layer under the next-ai-draw-io namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def next_ai_draw_io_i_memory_search(query: str, namespace: str = "next_ai_draw_io_i", k: int = 3) -> list:
    """Search OKTIMAS memory for next-ai-draw-io notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def next_ai_draw_io_i_get_info() -> dict:
    """Return next-ai-draw-io integration info for discovery/registry."""
    return {
        "name": "next-ai-draw-io",
        "repo": "https://github.com/DayuanJiang/next-ai-draw-io",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _NEXT_AI_DRAW_IO_I_AVAILABLE,
        "load_error": _NEXT_AI_DRAW_IO_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_next_ai_draw_io_i_available",
            "next_ai_draw_io_i_memory_add",
            "next_ai_draw_io_i_memory_search",
        ],
    }


__all__ = [
    "is_next_ai_draw_io_i_available",
    "next_ai_draw_io_i_memory_add",
    "next_ai_draw_io_i_memory_search",
    "next_ai_draw_io_i_get_info",
]

if _NEXT_AI_DRAW_IO_I_AVAILABLE:
    _logger.info("next-ai-draw-io adapter configured")
else:
    _logger.debug("next-ai-draw-io adapter not configured")
