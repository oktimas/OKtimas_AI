"""awesome sdks for ai agents integration for OKTIMAS.

awesome sdks for ai agents (unverified) [22] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/e2b-dev/awesome-ai-sdks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_AI_SDKS_URL',)
_AWESOME_AI_SDKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_AI_SDKS_ENDPOINT = _val
        break
_AWESOME_AI_SDKS_AVAILABLE = bool(_AWESOME_AI_SDKS_ENDPOINT)
_AWESOME_AI_SDKS_IMPORT_ERROR = None if _AWESOME_AI_SDKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome sdks for ai agents adapter"
)


_logger = logging.getLogger("oktimas.awesome_ai_sdks")


def is_awesome_ai_sdks_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_AI_SDKS_AVAILABLE


def awesome_ai_sdks_memory_add(text: str, namespace: str = "awesome_ai_sdks") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome sdks for ai agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_ai_sdks_memory_search(query: str, namespace: str = "awesome_ai_sdks", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome sdks for ai agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_ai_sdks_get_info() -> dict:
    """Return awesome sdks for ai agents integration info for discovery/registry."""
    return {
        "name": "awesome sdks for ai agents",
        "repo": "https://github.com/e2b-dev/awesome-ai-sdks",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_AI_SDKS_AVAILABLE,
        "load_error": _AWESOME_AI_SDKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_ai_sdks_available",
            "awesome_ai_sdks_memory_add",
            "awesome_ai_sdks_memory_search",
        ],
    }


__all__ = [
    "is_awesome_ai_sdks_available",
    "awesome_ai_sdks_memory_add",
    "awesome_ai_sdks_memory_search",
    "awesome_ai_sdks_get_info",
]

if _AWESOME_AI_SDKS_AVAILABLE:
    _logger.info("awesome sdks for ai agents adapter configured")
else:
    _logger.debug("awesome sdks for ai agents adapter not configured")
