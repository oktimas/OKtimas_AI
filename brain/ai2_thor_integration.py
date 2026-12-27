"""AI2-THOR integration for OKTIMAS.

AI2-THOR (unverified) [534] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/allenai/ai2thor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI2_THOR_URL',)
_AI2_THOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI2_THOR_ENDPOINT = _val
        break
_AI2_THOR_AVAILABLE = bool(_AI2_THOR_ENDPOINT)
_AI2_THOR_IMPORT_ERROR = None if _AI2_THOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI2-THOR adapter"
)


_logger = logging.getLogger("oktimas.ai2_thor")


def is_ai2_thor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI2_THOR_AVAILABLE


def ai2_thor_memory_add(text: str, namespace: str = "ai2_thor") -> str:
    """Store a note in the OKTIMAS memory layer under the AI2-THOR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai2_thor_memory_search(query: str, namespace: str = "ai2_thor", k: int = 3) -> list:
    """Search OKTIMAS memory for AI2-THOR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai2_thor_get_info() -> dict:
    """Return AI2-THOR integration info for discovery/registry."""
    return {
        "name": "AI2-THOR",
        "repo": "https://github.com/allenai/ai2thor",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI2_THOR_AVAILABLE,
        "load_error": _AI2_THOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai2_thor_available",
            "ai2_thor_memory_add",
            "ai2_thor_memory_search",
        ],
    }


__all__ = [
    "is_ai2_thor_available",
    "ai2_thor_memory_add",
    "ai2_thor_memory_search",
    "ai2_thor_get_info",
]

if _AI2_THOR_AVAILABLE:
    _logger.info("AI2-THOR adapter configured")
else:
    _logger.debug("AI2-THOR adapter not configured")
