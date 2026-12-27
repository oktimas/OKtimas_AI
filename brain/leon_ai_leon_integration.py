"""leon integration for OKTIMAS.

leon (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/leon-ai/leon

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEON_AI_LEON_URL',)
_LEON_AI_LEON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEON_AI_LEON_ENDPOINT = _val
        break
_LEON_AI_LEON_AVAILABLE = bool(_LEON_AI_LEON_ENDPOINT)
_LEON_AI_LEON_IMPORT_ERROR = None if _LEON_AI_LEON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the leon adapter"
)


_logger = logging.getLogger("oktimas.leon_ai_leon")


def is_leon_ai_leon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEON_AI_LEON_AVAILABLE


def leon_ai_leon_memory_add(text: str, namespace: str = "leon_ai_leon") -> str:
    """Store a note in the OKTIMAS memory layer under the leon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leon_ai_leon_memory_search(query: str, namespace: str = "leon_ai_leon", k: int = 3) -> list:
    """Search OKTIMAS memory for leon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leon_ai_leon_get_info() -> dict:
    """Return leon integration info for discovery/registry."""
    return {
        "name": "leon",
        "repo": "https://github.com/leon-ai/leon",
        "license": "MIT",
        "kind": "adapter",
        "available": _LEON_AI_LEON_AVAILABLE,
        "load_error": _LEON_AI_LEON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_leon_ai_leon_available",
            "leon_ai_leon_memory_add",
            "leon_ai_leon_memory_search",
        ],
    }


__all__ = [
    "is_leon_ai_leon_available",
    "leon_ai_leon_memory_add",
    "leon_ai_leon_memory_search",
    "leon_ai_leon_get_info",
]

if _LEON_AI_LEON_AVAILABLE:
    _logger.info("leon adapter configured")
else:
    _logger.debug("leon adapter not configured")
