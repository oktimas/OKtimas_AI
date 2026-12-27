"""standardebooks/tools integration for OKTIMAS.

standardebooks/tools (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/standardebooks/tools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STANDARDEBOOKS_TOOLS_URL',)
_STANDARDEBOOKS_TOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STANDARDEBOOKS_TOOLS_ENDPOINT = _val
        break
_STANDARDEBOOKS_TOOLS_AVAILABLE = bool(_STANDARDEBOOKS_TOOLS_ENDPOINT)
_STANDARDEBOOKS_TOOLS_IMPORT_ERROR = None if _STANDARDEBOOKS_TOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the standardebooks/tools adapter"
)


_logger = logging.getLogger("oktimas.standardebooks_tools")


def is_standardebooks_tools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STANDARDEBOOKS_TOOLS_AVAILABLE


def standardebooks_tools_memory_add(text: str, namespace: str = "standardebooks_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the standardebooks/tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def standardebooks_tools_memory_search(query: str, namespace: str = "standardebooks_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for standardebooks/tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def standardebooks_tools_get_info() -> dict:
    """Return standardebooks/tools integration info for discovery/registry."""
    return {
        "name": "standardebooks/tools",
        "repo": "https://github.com/standardebooks/tools",
        "license": "unverified",
        "kind": "adapter",
        "available": _STANDARDEBOOKS_TOOLS_AVAILABLE,
        "load_error": _STANDARDEBOOKS_TOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_standardebooks_tools_available",
            "standardebooks_tools_memory_add",
            "standardebooks_tools_memory_search",
        ],
    }


__all__ = [
    "is_standardebooks_tools_available",
    "standardebooks_tools_memory_add",
    "standardebooks_tools_memory_search",
    "standardebooks_tools_get_info",
]

if _STANDARDEBOOKS_TOOLS_AVAILABLE:
    _logger.info("standardebooks/tools adapter configured")
else:
    _logger.debug("standardebooks/tools adapter not configured")
