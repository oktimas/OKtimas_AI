"""Jina Reader integration for OKTIMAS.

Jina Reader (Apache-2.0) [B89] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jina-ai/reader

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JINA_READER_URL',)
_JINA_READER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JINA_READER_ENDPOINT = _val
        break
_JINA_READER_AVAILABLE = bool(_JINA_READER_ENDPOINT)
_JINA_READER_IMPORT_ERROR = None if _JINA_READER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jina Reader adapter"
)


_logger = logging.getLogger("oktimas.jina_reader")


def is_jina_reader_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JINA_READER_AVAILABLE


def jina_reader_memory_add(text: str, namespace: str = "jina_reader") -> str:
    """Store a note in the OKTIMAS memory layer under the Jina Reader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jina_reader_memory_search(query: str, namespace: str = "jina_reader", k: int = 3) -> list:
    """Search OKTIMAS memory for Jina Reader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jina_reader_get_info() -> dict:
    """Return Jina Reader integration info for discovery/registry."""
    return {
        "name": "Jina Reader",
        "repo": "https://github.com/jina-ai/reader",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _JINA_READER_AVAILABLE,
        "load_error": _JINA_READER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jina_reader_available",
            "jina_reader_memory_add",
            "jina_reader_memory_search",
        ],
    }


__all__ = [
    "is_jina_reader_available",
    "jina_reader_memory_add",
    "jina_reader_memory_search",
    "jina_reader_get_info",
]

if _JINA_READER_AVAILABLE:
    _logger.info("Jina Reader adapter configured")
else:
    _logger.debug("Jina Reader adapter not configured")
