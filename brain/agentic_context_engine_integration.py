"""agentic-context-engine integration for OKTIMAS.

agentic-context-engine (Apache-2.0) [114] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kayba-ai/agentic-context-engine

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTIC_CONTEXT_ENGINE_URL',)
_AGENTIC_CONTEXT_ENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTIC_CONTEXT_ENGINE_ENDPOINT = _val
        break
_AGENTIC_CONTEXT_ENGINE_AVAILABLE = bool(_AGENTIC_CONTEXT_ENGINE_ENDPOINT)
_AGENTIC_CONTEXT_ENGINE_IMPORT_ERROR = None if _AGENTIC_CONTEXT_ENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentic-context-engine adapter"
)


_logger = logging.getLogger("oktimas.agentic_context_engine")


def is_agentic_context_engine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTIC_CONTEXT_ENGINE_AVAILABLE


def agentic_context_engine_memory_add(text: str, namespace: str = "agentic_context_engine") -> str:
    """Store a note in the OKTIMAS memory layer under the agentic-context-engine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentic_context_engine_memory_search(query: str, namespace: str = "agentic_context_engine", k: int = 3) -> list:
    """Search OKTIMAS memory for agentic-context-engine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentic_context_engine_get_info() -> dict:
    """Return agentic-context-engine integration info for discovery/registry."""
    return {
        "name": "agentic-context-engine",
        "repo": "https://github.com/kayba-ai/agentic-context-engine",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENTIC_CONTEXT_ENGINE_AVAILABLE,
        "load_error": _AGENTIC_CONTEXT_ENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentic_context_engine_available",
            "agentic_context_engine_memory_add",
            "agentic_context_engine_memory_search",
        ],
    }


__all__ = [
    "is_agentic_context_engine_available",
    "agentic_context_engine_memory_add",
    "agentic_context_engine_memory_search",
    "agentic_context_engine_get_info",
]

if _AGENTIC_CONTEXT_ENGINE_AVAILABLE:
    _logger.info("agentic-context-engine adapter configured")
else:
    _logger.debug("agentic-context-engine adapter not configured")
