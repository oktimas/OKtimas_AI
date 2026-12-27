"""OpenAI Codex integration for OKTIMAS.

Provides OpenAI Codex capabilities integrated into the OKTIMAS framework.
OpenAI Codex CLI coding agent

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/openai/codex
"""

from __future__ import annotations

import logging
import os

# OpenAI Codex integration - only load if available
_CODEX_AVAILABLE = False
_CODEX_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_CODEX_AVAILABLE = False
_CODEX_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.codex")


def is_codex_available() -> bool:
    """Check if OpenAI Codex is available in the current environment."""
    return _CODEX_AVAILABLE


def codex_memory_add(text: str, namespace: str = "codex") -> str:
    """Add memory using OpenAI Codex namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codex_memory_search(query: str, namespace: str = "codex", k: int = 3) -> list:
    """Search memory using OpenAI Codex query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codex_get_info() -> dict:
    """Return OpenAI Codex integration info for discovery/registry."""
    info = {
        "name": "OpenAI Codex",
        "repo": "https://github.com/openai/codex",
        "license": "Apache-2.0",
        "available": _CODEX_AVAILABLE,
        "load_error": _CODEX_IMPORT_ERROR,
        "capabilities": [
            "is_codex_available",
            "codex_memory_add",
            "codex_memory_search",
        ],
    }
    info["env_required"] = ['OPENAI_API_KEY']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['OPENAI_API_KEY']}
    return info


__all__ = [
    "is_codex_available",
    "codex_memory_add",
    "codex_memory_search",
    "codex_get_info",
]

if _CODEX_AVAILABLE:
    _logger.info("OpenAI Codex integration loaded successfully")
else:
    _logger.debug("OpenAI Codex not available - integration will be no-op")
