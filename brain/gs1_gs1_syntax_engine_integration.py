"""gs1/gs1-syntax-engine integration for OKTIMAS.

gs1/gs1-syntax-engine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gs1/gs1-syntax-engine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GS1_GS1_SYNTAX_ENGINE_URL',)
_GS1_GS1_SYNTAX_ENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GS1_GS1_SYNTAX_ENGINE_ENDPOINT = _val
        break
_GS1_GS1_SYNTAX_ENGINE_AVAILABLE = bool(_GS1_GS1_SYNTAX_ENGINE_ENDPOINT)
_GS1_GS1_SYNTAX_ENGINE_IMPORT_ERROR = None if _GS1_GS1_SYNTAX_ENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gs1/gs1-syntax-engine adapter"
)


_logger = logging.getLogger("oktimas.gs1_gs1_syntax_engine")


def is_gs1_gs1_syntax_engine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GS1_GS1_SYNTAX_ENGINE_AVAILABLE


def gs1_gs1_syntax_engine_memory_add(text: str, namespace: str = "gs1_gs1_syntax_engine") -> str:
    """Store a note in the OKTIMAS memory layer under the gs1/gs1-syntax-engine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gs1_gs1_syntax_engine_memory_search(query: str, namespace: str = "gs1_gs1_syntax_engine", k: int = 3) -> list:
    """Search OKTIMAS memory for gs1/gs1-syntax-engine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gs1_gs1_syntax_engine_get_info() -> dict:
    """Return gs1/gs1-syntax-engine integration info for discovery/registry."""
    return {
        "name": "gs1/gs1-syntax-engine",
        "repo": "https://github.com/gs1/gs1-syntax-engine",
        "license": "unverified",
        "kind": "adapter",
        "available": _GS1_GS1_SYNTAX_ENGINE_AVAILABLE,
        "load_error": _GS1_GS1_SYNTAX_ENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gs1_gs1_syntax_engine_available",
            "gs1_gs1_syntax_engine_memory_add",
            "gs1_gs1_syntax_engine_memory_search",
        ],
    }


__all__ = [
    "is_gs1_gs1_syntax_engine_available",
    "gs1_gs1_syntax_engine_memory_add",
    "gs1_gs1_syntax_engine_memory_search",
    "gs1_gs1_syntax_engine_get_info",
]

if _GS1_GS1_SYNTAX_ENGINE_AVAILABLE:
    _logger.info("gs1/gs1-syntax-engine adapter configured")
else:
    _logger.debug("gs1/gs1-syntax-engine adapter not configured")
