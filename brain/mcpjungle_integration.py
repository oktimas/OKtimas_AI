"""MCPJungle integration for OKTIMAS.

MCPJungle (unverified) [591] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mcpjungle/MCPJungle

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCPJUNGLE_URL',)
_MCPJUNGLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCPJUNGLE_ENDPOINT = _val
        break
_MCPJUNGLE_AVAILABLE = bool(_MCPJUNGLE_ENDPOINT)
_MCPJUNGLE_IMPORT_ERROR = None if _MCPJUNGLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCPJungle adapter"
)


_logger = logging.getLogger("oktimas.mcpjungle")


def is_mcpjungle_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCPJUNGLE_AVAILABLE


def mcpjungle_memory_add(text: str, namespace: str = "mcpjungle") -> str:
    """Store a note in the OKTIMAS memory layer under the MCPJungle namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcpjungle_memory_search(query: str, namespace: str = "mcpjungle", k: int = 3) -> list:
    """Search OKTIMAS memory for MCPJungle notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcpjungle_get_info() -> dict:
    """Return MCPJungle integration info for discovery/registry."""
    return {
        "name": "MCPJungle",
        "repo": "https://github.com/mcpjungle/MCPJungle",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCPJUNGLE_AVAILABLE,
        "load_error": _MCPJUNGLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcpjungle_available",
            "mcpjungle_memory_add",
            "mcpjungle_memory_search",
        ],
    }


__all__ = [
    "is_mcpjungle_available",
    "mcpjungle_memory_add",
    "mcpjungle_memory_search",
    "mcpjungle_get_info",
]

if _MCPJUNGLE_AVAILABLE:
    _logger.info("MCPJungle adapter configured")
else:
    _logger.debug("MCPJungle adapter not configured")
