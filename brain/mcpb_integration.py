"""MCPB integration for OKTIMAS.

MCPB (unverified) [594] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/mcpb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCPB_URL',)
_MCPB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCPB_ENDPOINT = _val
        break
_MCPB_AVAILABLE = bool(_MCPB_ENDPOINT)
_MCPB_IMPORT_ERROR = None if _MCPB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCPB adapter"
)


_logger = logging.getLogger("oktimas.mcpb")


def is_mcpb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCPB_AVAILABLE


def mcpb_memory_add(text: str, namespace: str = "mcpb") -> str:
    """Store a note in the OKTIMAS memory layer under the MCPB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcpb_memory_search(query: str, namespace: str = "mcpb", k: int = 3) -> list:
    """Search OKTIMAS memory for MCPB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcpb_get_info() -> dict:
    """Return MCPB integration info for discovery/registry."""
    return {
        "name": "MCPB",
        "repo": "https://github.com/modelcontextprotocol/mcpb",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCPB_AVAILABLE,
        "load_error": _MCPB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcpb_available",
            "mcpb_memory_add",
            "mcpb_memory_search",
        ],
    }


__all__ = [
    "is_mcpb_available",
    "mcpb_memory_add",
    "mcpb_memory_search",
    "mcpb_get_info",
]

if _MCPB_AVAILABLE:
    _logger.info("MCPB adapter configured")
else:
    _logger.debug("MCPB adapter not configured")
