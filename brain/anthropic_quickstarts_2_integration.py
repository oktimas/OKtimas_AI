"""anthropics/anthropic-quickstarts integration for OKTIMAS.

anthropics/anthropic-quickstarts (unverified) [1252] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/claude-quickstarts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ANTHROPIC_QUICKSTARTS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANTHROPIC_QUICKSTARTS_2_ENDPOINT = _val
        break
_ANTHROPIC_QUICKSTARTS_2_AVAILABLE = bool(_ANTHROPIC_QUICKSTARTS_2_ENDPOINT)
_ANTHROPIC_QUICKSTARTS_2_IMPORT_ERROR = None if _ANTHROPIC_QUICKSTARTS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anthropics/anthropic-quickstarts adapter"
)


_logger = logging.getLogger("oktimas.anthropic_quickstarts_2")


def is_anthropic_quickstarts_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANTHROPIC_QUICKSTARTS_2_AVAILABLE


def anthropic_quickstarts_2_memory_add(text: str, namespace: str = "anthropic_quickstarts_2") -> str:
    """Store a note in the OKTIMAS memory layer under the anthropics/anthropic-quickstarts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropic_quickstarts_2_memory_search(query: str, namespace: str = "anthropic_quickstarts_2", k: int = 3) -> list:
    """Search OKTIMAS memory for anthropics/anthropic-quickstarts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anthropic_quickstarts_2_get_info() -> dict:
    """Return anthropics/anthropic-quickstarts integration info for discovery/registry."""
    return {
        "name": "anthropics/anthropic-quickstarts",
        "repo": "https://github.com/anthropics/claude-quickstarts",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANTHROPIC_QUICKSTARTS_2_AVAILABLE,
        "load_error": _ANTHROPIC_QUICKSTARTS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anthropic_quickstarts_2_available",
            "anthropic_quickstarts_2_memory_add",
            "anthropic_quickstarts_2_memory_search",
        ],
    }


__all__ = [
    "is_anthropic_quickstarts_2_available",
    "anthropic_quickstarts_2_memory_add",
    "anthropic_quickstarts_2_memory_search",
    "anthropic_quickstarts_2_get_info",
]

if _ANTHROPIC_QUICKSTARTS_2_AVAILABLE:
    _logger.info("anthropics/anthropic-quickstarts adapter configured")
else:
    _logger.debug("anthropics/anthropic-quickstarts adapter not configured")
