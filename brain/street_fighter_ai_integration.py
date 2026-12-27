"""street fighter AI integration for OKTIMAS.

street fighter AI (Apache-2.0) [48] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/linyiLYi/street-fighter-ai

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STREET_FIGHTER_AI_URL',)
_STREET_FIGHTER_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STREET_FIGHTER_AI_ENDPOINT = _val
        break
_STREET_FIGHTER_AI_AVAILABLE = bool(_STREET_FIGHTER_AI_ENDPOINT)
_STREET_FIGHTER_AI_IMPORT_ERROR = None if _STREET_FIGHTER_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the street fighter AI adapter"
)


_logger = logging.getLogger("oktimas.street_fighter_ai")


def is_street_fighter_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STREET_FIGHTER_AI_AVAILABLE


def street_fighter_ai_memory_add(text: str, namespace: str = "street_fighter_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the street fighter AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def street_fighter_ai_memory_search(query: str, namespace: str = "street_fighter_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for street fighter AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def street_fighter_ai_get_info() -> dict:
    """Return street fighter AI integration info for discovery/registry."""
    return {
        "name": "street fighter AI",
        "repo": "https://github.com/linyiLYi/street-fighter-ai",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _STREET_FIGHTER_AI_AVAILABLE,
        "load_error": _STREET_FIGHTER_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_street_fighter_ai_available",
            "street_fighter_ai_memory_add",
            "street_fighter_ai_memory_search",
        ],
    }


__all__ = [
    "is_street_fighter_ai_available",
    "street_fighter_ai_memory_add",
    "street_fighter_ai_memory_search",
    "street_fighter_ai_get_info",
]

if _STREET_FIGHTER_AI_AVAILABLE:
    _logger.info("street fighter AI adapter configured")
else:
    _logger.debug("street fighter AI adapter not configured")
