"""Moatless Tools integration for OKTIMAS.

Moatless Tools (unverified) [467] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aorwall/moatless-tools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MOATLESS_TOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOATLESS_TOOLS_ENDPOINT = _val
        break
_MOATLESS_TOOLS_AVAILABLE = bool(_MOATLESS_TOOLS_ENDPOINT)
_MOATLESS_TOOLS_IMPORT_ERROR = None if _MOATLESS_TOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Moatless Tools adapter"
)


_logger = logging.getLogger("oktimas.moatless_tools")


def is_moatless_tools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOATLESS_TOOLS_AVAILABLE


def moatless_tools_memory_add(text: str, namespace: str = "moatless_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the Moatless Tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moatless_tools_memory_search(query: str, namespace: str = "moatless_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for Moatless Tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moatless_tools_get_info() -> dict:
    """Return Moatless Tools integration info for discovery/registry."""
    return {
        "name": "Moatless Tools",
        "repo": "https://github.com/aorwall/moatless-tools",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOATLESS_TOOLS_AVAILABLE,
        "load_error": _MOATLESS_TOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moatless_tools_available",
            "moatless_tools_memory_add",
            "moatless_tools_memory_search",
        ],
    }


__all__ = [
    "is_moatless_tools_available",
    "moatless_tools_memory_add",
    "moatless_tools_memory_search",
    "moatless_tools_get_info",
]

if _MOATLESS_TOOLS_AVAILABLE:
    _logger.info("Moatless Tools adapter configured")
else:
    _logger.debug("Moatless Tools adapter not configured")
