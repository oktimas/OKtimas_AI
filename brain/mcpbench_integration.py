"""MCPBench integration for OKTIMAS.

MCPBench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelscope/mcpbench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCPBENCH_URL',)
_MCPBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCPBENCH_ENDPOINT = _val
        break
_MCPBENCH_AVAILABLE = bool(_MCPBENCH_ENDPOINT)
_MCPBENCH_IMPORT_ERROR = None if _MCPBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCPBench adapter"
)


_logger = logging.getLogger("oktimas.mcpbench")


def is_mcpbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCPBENCH_AVAILABLE


def mcpbench_memory_add(text: str, namespace: str = "mcpbench") -> str:
    """Store a note in the OKTIMAS memory layer under the MCPBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcpbench_memory_search(query: str, namespace: str = "mcpbench", k: int = 3) -> list:
    """Search OKTIMAS memory for MCPBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcpbench_get_info() -> dict:
    """Return MCPBench integration info for discovery/registry."""
    return {
        "name": "MCPBench",
        "repo": "https://github.com/modelscope/mcpbench",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCPBENCH_AVAILABLE,
        "load_error": _MCPBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcpbench_available",
            "mcpbench_memory_add",
            "mcpbench_memory_search",
        ],
    }


__all__ = [
    "is_mcpbench_available",
    "mcpbench_memory_add",
    "mcpbench_memory_search",
    "mcpbench_get_info",
]

if _MCPBENCH_AVAILABLE:
    _logger.info("MCPBench adapter configured")
else:
    _logger.debug("MCPBench adapter not configured")
