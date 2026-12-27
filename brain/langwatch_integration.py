"""langwatch integration for OKTIMAS.

langwatch (Apache-2.0) [80] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langwatch/langwatch

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGWATCH_URL',)
_LANGWATCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGWATCH_ENDPOINT = _val
        break
_LANGWATCH_AVAILABLE = bool(_LANGWATCH_ENDPOINT)
_LANGWATCH_IMPORT_ERROR = None if _LANGWATCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the langwatch adapter"
)


_logger = logging.getLogger("oktimas.langwatch")


def is_langwatch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGWATCH_AVAILABLE


def langwatch_memory_add(text: str, namespace: str = "langwatch") -> str:
    """Store a note in the OKTIMAS memory layer under the langwatch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langwatch_memory_search(query: str, namespace: str = "langwatch", k: int = 3) -> list:
    """Search OKTIMAS memory for langwatch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langwatch_get_info() -> dict:
    """Return langwatch integration info for discovery/registry."""
    return {
        "name": "langwatch",
        "repo": "https://github.com/langwatch/langwatch",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LANGWATCH_AVAILABLE,
        "load_error": _LANGWATCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langwatch_available",
            "langwatch_memory_add",
            "langwatch_memory_search",
        ],
    }


__all__ = [
    "is_langwatch_available",
    "langwatch_memory_add",
    "langwatch_memory_search",
    "langwatch_get_info",
]

if _LANGWATCH_AVAILABLE:
    _logger.info("langwatch adapter configured")
else:
    _logger.debug("langwatch adapter not configured")
