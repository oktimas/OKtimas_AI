"""magic-context integration for OKTIMAS.

magic-context (MIT) [23] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cortexkit/magic-context

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAGIC_CONTEXT_I_URL',)
_MAGIC_CONTEXT_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGIC_CONTEXT_I_ENDPOINT = _val
        break
_MAGIC_CONTEXT_I_AVAILABLE = bool(_MAGIC_CONTEXT_I_ENDPOINT)
_MAGIC_CONTEXT_I_IMPORT_ERROR = None if _MAGIC_CONTEXT_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the magic-context adapter"
)


_logger = logging.getLogger("oktimas.magic_context_i")


def is_magic_context_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGIC_CONTEXT_I_AVAILABLE


def magic_context_i_memory_add(text: str, namespace: str = "magic_context_i") -> str:
    """Store a note in the OKTIMAS memory layer under the magic-context namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magic_context_i_memory_search(query: str, namespace: str = "magic_context_i", k: int = 3) -> list:
    """Search OKTIMAS memory for magic-context notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magic_context_i_get_info() -> dict:
    """Return magic-context integration info for discovery/registry."""
    return {
        "name": "magic-context",
        "repo": "https://github.com/cortexkit/magic-context",
        "license": "MIT",
        "kind": "adapter",
        "available": _MAGIC_CONTEXT_I_AVAILABLE,
        "load_error": _MAGIC_CONTEXT_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magic_context_i_available",
            "magic_context_i_memory_add",
            "magic_context_i_memory_search",
        ],
    }


__all__ = [
    "is_magic_context_i_available",
    "magic_context_i_memory_add",
    "magic_context_i_memory_search",
    "magic_context_i_get_info",
]

if _MAGIC_CONTEXT_I_AVAILABLE:
    _logger.info("magic-context adapter configured")
else:
    _logger.debug("magic-context adapter not configured")
