"""context-mode integration for OKTIMAS.

context-mode (NOASSERTION) [6] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mksglu/context-mode

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONTEXT_MODE_URL',)
_CONTEXT_MODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONTEXT_MODE_ENDPOINT = _val
        break
_CONTEXT_MODE_AVAILABLE = bool(_CONTEXT_MODE_ENDPOINT)
_CONTEXT_MODE_IMPORT_ERROR = None if _CONTEXT_MODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the context-mode adapter"
)


_logger = logging.getLogger("oktimas.context_mode")


def is_context_mode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONTEXT_MODE_AVAILABLE


def context_mode_memory_add(text: str, namespace: str = "context_mode") -> str:
    """Store a note in the OKTIMAS memory layer under the context-mode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def context_mode_memory_search(query: str, namespace: str = "context_mode", k: int = 3) -> list:
    """Search OKTIMAS memory for context-mode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def context_mode_get_info() -> dict:
    """Return context-mode integration info for discovery/registry."""
    return {
        "name": "context-mode",
        "repo": "https://github.com/mksglu/context-mode",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _CONTEXT_MODE_AVAILABLE,
        "load_error": _CONTEXT_MODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_context_mode_available",
            "context_mode_memory_add",
            "context_mode_memory_search",
        ],
    }


__all__ = [
    "is_context_mode_available",
    "context_mode_memory_add",
    "context_mode_memory_search",
    "context_mode_get_info",
]

if _CONTEXT_MODE_AVAILABLE:
    _logger.info("context-mode adapter configured")
else:
    _logger.debug("context-mode adapter not configured")
