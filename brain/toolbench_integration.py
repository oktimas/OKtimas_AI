"""ToolBench integration for OKTIMAS.

ToolBench (Apache-2.0) [B197] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenBMB/ToolBench

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOOLBENCH_DIR',)
_TOOLBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOOLBENCH_ENDPOINT = _val
        break
_TOOLBENCH_AVAILABLE = bool(_TOOLBENCH_ENDPOINT)
_TOOLBENCH_IMPORT_ERROR = None if _TOOLBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ToolBench adapter"
)


_logger = logging.getLogger("oktimas.toolbench")


def is_toolbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOOLBENCH_AVAILABLE


def toolbench_memory_add(text: str, namespace: str = "toolbench") -> str:
    """Store a note in the OKTIMAS memory layer under the ToolBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def toolbench_memory_search(query: str, namespace: str = "toolbench", k: int = 3) -> list:
    """Search OKTIMAS memory for ToolBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def toolbench_get_info() -> dict:
    """Return ToolBench integration info for discovery/registry."""
    return {
        "name": "ToolBench",
        "repo": "https://github.com/OpenBMB/ToolBench",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _TOOLBENCH_AVAILABLE,
        "load_error": _TOOLBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_toolbench_available",
            "toolbench_memory_add",
            "toolbench_memory_search",
        ],
    }


__all__ = [
    "is_toolbench_available",
    "toolbench_memory_add",
    "toolbench_memory_search",
    "toolbench_get_info",
]

if _TOOLBENCH_AVAILABLE:
    _logger.info("ToolBench adapter configured")
else:
    _logger.debug("ToolBench adapter not configured")
