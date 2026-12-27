"""petergyang/no-ai-slop integration for OKTIMAS.

petergyang/no-ai-slop (MIT) [1672] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/petergyang/no-ai-slop

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NO_AI_SLOP_URL',)
_NO_AI_SLOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NO_AI_SLOP_ENDPOINT = _val
        break
_NO_AI_SLOP_AVAILABLE = bool(_NO_AI_SLOP_ENDPOINT)
_NO_AI_SLOP_IMPORT_ERROR = None if _NO_AI_SLOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the petergyang/no-ai-slop adapter"
)


_logger = logging.getLogger("oktimas.no_ai_slop")


def is_no_ai_slop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NO_AI_SLOP_AVAILABLE


def no_ai_slop_memory_add(text: str, namespace: str = "no_ai_slop") -> str:
    """Store a note in the OKTIMAS memory layer under the petergyang/no-ai-slop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def no_ai_slop_memory_search(query: str, namespace: str = "no_ai_slop", k: int = 3) -> list:
    """Search OKTIMAS memory for petergyang/no-ai-slop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def no_ai_slop_get_info() -> dict:
    """Return petergyang/no-ai-slop integration info for discovery/registry."""
    return {
        "name": "petergyang/no-ai-slop",
        "repo": "https://github.com/petergyang/no-ai-slop",
        "license": "MIT",
        "kind": "adapter",
        "available": _NO_AI_SLOP_AVAILABLE,
        "load_error": _NO_AI_SLOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_no_ai_slop_available",
            "no_ai_slop_memory_add",
            "no_ai_slop_memory_search",
        ],
    }


__all__ = [
    "is_no_ai_slop_available",
    "no_ai_slop_memory_add",
    "no_ai_slop_memory_search",
    "no_ai_slop_get_info",
]

if _NO_AI_SLOP_AVAILABLE:
    _logger.info("petergyang/no-ai-slop adapter configured")
else:
    _logger.debug("petergyang/no-ai-slop adapter not configured")
