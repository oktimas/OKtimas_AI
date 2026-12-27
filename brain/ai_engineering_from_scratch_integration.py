"""ai-engineering-from-scratch integration for OKTIMAS.

ai-engineering-from-scratch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rohitg00/ai-engineering-from-scratch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_ENGINEERING_FROM_SCRATCH_URL',)
_AI_ENGINEERING_FROM_SCRATCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_ENGINEERING_FROM_SCRATCH_ENDPOINT = _val
        break
_AI_ENGINEERING_FROM_SCRATCH_AVAILABLE = bool(_AI_ENGINEERING_FROM_SCRATCH_ENDPOINT)
_AI_ENGINEERING_FROM_SCRATCH_IMPORT_ERROR = None if _AI_ENGINEERING_FROM_SCRATCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-engineering-from-scratch adapter"
)


_logger = logging.getLogger("oktimas.ai_engineering_from_scratch")


def is_ai_engineering_from_scratch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_ENGINEERING_FROM_SCRATCH_AVAILABLE


def ai_engineering_from_scratch_memory_add(text: str, namespace: str = "ai_engineering_from_scratch") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-engineering-from-scratch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_engineering_from_scratch_memory_search(query: str, namespace: str = "ai_engineering_from_scratch", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-engineering-from-scratch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_engineering_from_scratch_get_info() -> dict:
    """Return ai-engineering-from-scratch integration info for discovery/registry."""
    return {
        "name": "ai-engineering-from-scratch",
        "repo": "https://github.com/rohitg00/ai-engineering-from-scratch",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_ENGINEERING_FROM_SCRATCH_AVAILABLE,
        "load_error": _AI_ENGINEERING_FROM_SCRATCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_engineering_from_scratch_available",
            "ai_engineering_from_scratch_memory_add",
            "ai_engineering_from_scratch_memory_search",
        ],
    }


__all__ = [
    "is_ai_engineering_from_scratch_available",
    "ai_engineering_from_scratch_memory_add",
    "ai_engineering_from_scratch_memory_search",
    "ai_engineering_from_scratch_get_info",
]

if _AI_ENGINEERING_FROM_SCRATCH_AVAILABLE:
    _logger.info("ai-engineering-from-scratch adapter configured")
else:
    _logger.debug("ai-engineering-from-scratch adapter not configured")
