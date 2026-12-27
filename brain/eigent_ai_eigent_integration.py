"""eigent integration for OKTIMAS.

eigent (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eigent-ai/eigent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EIGENT_AI_EIGENT_URL',)
_EIGENT_AI_EIGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EIGENT_AI_EIGENT_ENDPOINT = _val
        break
_EIGENT_AI_EIGENT_AVAILABLE = bool(_EIGENT_AI_EIGENT_ENDPOINT)
_EIGENT_AI_EIGENT_IMPORT_ERROR = None if _EIGENT_AI_EIGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eigent adapter"
)


_logger = logging.getLogger("oktimas.eigent_ai_eigent")


def is_eigent_ai_eigent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EIGENT_AI_EIGENT_AVAILABLE


def eigent_ai_eigent_memory_add(text: str, namespace: str = "eigent_ai_eigent") -> str:
    """Store a note in the OKTIMAS memory layer under the eigent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eigent_ai_eigent_memory_search(query: str, namespace: str = "eigent_ai_eigent", k: int = 3) -> list:
    """Search OKTIMAS memory for eigent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eigent_ai_eigent_get_info() -> dict:
    """Return eigent integration info for discovery/registry."""
    return {
        "name": "eigent",
        "repo": "https://github.com/eigent-ai/eigent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _EIGENT_AI_EIGENT_AVAILABLE,
        "load_error": _EIGENT_AI_EIGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eigent_ai_eigent_available",
            "eigent_ai_eigent_memory_add",
            "eigent_ai_eigent_memory_search",
        ],
    }


__all__ = [
    "is_eigent_ai_eigent_available",
    "eigent_ai_eigent_memory_add",
    "eigent_ai_eigent_memory_search",
    "eigent_ai_eigent_get_info",
]

if _EIGENT_AI_EIGENT_AVAILABLE:
    _logger.info("eigent adapter configured")
else:
    _logger.debug("eigent adapter not configured")
