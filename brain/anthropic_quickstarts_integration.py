"""Anthropic Quickstarts integration for OKTIMAS.

Anthropic Quickstarts (MIT) [B99] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/anthropic-quickstarts

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANTHROPIC_QUICKSTARTS_DIR',)
_ANTHROPIC_QUICKSTARTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANTHROPIC_QUICKSTARTS_ENDPOINT = _val
        break
_ANTHROPIC_QUICKSTARTS_AVAILABLE = bool(_ANTHROPIC_QUICKSTARTS_ENDPOINT)
_ANTHROPIC_QUICKSTARTS_IMPORT_ERROR = None if _ANTHROPIC_QUICKSTARTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Anthropic Quickstarts adapter"
)


_logger = logging.getLogger("oktimas.anthropic_quickstarts")


def is_anthropic_quickstarts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANTHROPIC_QUICKSTARTS_AVAILABLE


def anthropic_quickstarts_memory_add(text: str, namespace: str = "anthropic_quickstarts") -> str:
    """Store a note in the OKTIMAS memory layer under the Anthropic Quickstarts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropic_quickstarts_memory_search(query: str, namespace: str = "anthropic_quickstarts", k: int = 3) -> list:
    """Search OKTIMAS memory for Anthropic Quickstarts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anthropic_quickstarts_get_info() -> dict:
    """Return Anthropic Quickstarts integration info for discovery/registry."""
    return {
        "name": "Anthropic Quickstarts",
        "repo": "https://github.com/anthropics/anthropic-quickstarts",
        "license": "MIT",
        "kind": "adapter",
        "available": _ANTHROPIC_QUICKSTARTS_AVAILABLE,
        "load_error": _ANTHROPIC_QUICKSTARTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anthropic_quickstarts_available",
            "anthropic_quickstarts_memory_add",
            "anthropic_quickstarts_memory_search",
        ],
    }


__all__ = [
    "is_anthropic_quickstarts_available",
    "anthropic_quickstarts_memory_add",
    "anthropic_quickstarts_memory_search",
    "anthropic_quickstarts_get_info",
]

if _ANTHROPIC_QUICKSTARTS_AVAILABLE:
    _logger.info("Anthropic Quickstarts adapter configured")
else:
    _logger.debug("Anthropic Quickstarts adapter not configured")
