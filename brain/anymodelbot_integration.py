"""AnyModelBot integration for OKTIMAS.

AnyModelBot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelflare-ai/anymodelbot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANYMODELBOT_URL',)
_ANYMODELBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANYMODELBOT_ENDPOINT = _val
        break
_ANYMODELBOT_AVAILABLE = bool(_ANYMODELBOT_ENDPOINT)
_ANYMODELBOT_IMPORT_ERROR = None if _ANYMODELBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AnyModelBot adapter"
)


_logger = logging.getLogger("oktimas.anymodelbot")


def is_anymodelbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANYMODELBOT_AVAILABLE


def anymodelbot_memory_add(text: str, namespace: str = "anymodelbot") -> str:
    """Store a note in the OKTIMAS memory layer under the AnyModelBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anymodelbot_memory_search(query: str, namespace: str = "anymodelbot", k: int = 3) -> list:
    """Search OKTIMAS memory for AnyModelBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anymodelbot_get_info() -> dict:
    """Return AnyModelBot integration info for discovery/registry."""
    return {
        "name": "AnyModelBot",
        "repo": "https://github.com/modelflare-ai/anymodelbot",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANYMODELBOT_AVAILABLE,
        "load_error": _ANYMODELBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anymodelbot_available",
            "anymodelbot_memory_add",
            "anymodelbot_memory_search",
        ],
    }


__all__ = [
    "is_anymodelbot_available",
    "anymodelbot_memory_add",
    "anymodelbot_memory_search",
    "anymodelbot_get_info",
]

if _ANYMODELBOT_AVAILABLE:
    _logger.info("AnyModelBot adapter configured")
else:
    _logger.debug("AnyModelBot adapter not configured")
