"""english compiler integration for OKTIMAS.

english compiler (MIT) [84] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/uilicious/english-compiler

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ENGLISH_COMPILER_URL',)
_ENGLISH_COMPILER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENGLISH_COMPILER_ENDPOINT = _val
        break
_ENGLISH_COMPILER_AVAILABLE = bool(_ENGLISH_COMPILER_ENDPOINT)
_ENGLISH_COMPILER_IMPORT_ERROR = None if _ENGLISH_COMPILER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the english compiler adapter"
)


_logger = logging.getLogger("oktimas.english_compiler")


def is_english_compiler_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENGLISH_COMPILER_AVAILABLE


def english_compiler_memory_add(text: str, namespace: str = "english_compiler") -> str:
    """Store a note in the OKTIMAS memory layer under the english compiler namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def english_compiler_memory_search(query: str, namespace: str = "english_compiler", k: int = 3) -> list:
    """Search OKTIMAS memory for english compiler notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def english_compiler_get_info() -> dict:
    """Return english compiler integration info for discovery/registry."""
    return {
        "name": "english compiler",
        "repo": "https://github.com/uilicious/english-compiler",
        "license": "MIT",
        "kind": "adapter",
        "available": _ENGLISH_COMPILER_AVAILABLE,
        "load_error": _ENGLISH_COMPILER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_english_compiler_available",
            "english_compiler_memory_add",
            "english_compiler_memory_search",
        ],
    }


__all__ = [
    "is_english_compiler_available",
    "english_compiler_memory_add",
    "english_compiler_memory_search",
    "english_compiler_get_info",
]

if _ENGLISH_COMPILER_AVAILABLE:
    _logger.info("english compiler adapter configured")
else:
    _logger.debug("english compiler adapter not configured")
