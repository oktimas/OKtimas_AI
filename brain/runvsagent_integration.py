"""RunVSAgent integration for OKTIMAS.

RunVSAgent (Apache-2.0) [148] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wecode-ai/RunVSAgent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUNVSAGENT_URL',)
_RUNVSAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUNVSAGENT_ENDPOINT = _val
        break
_RUNVSAGENT_AVAILABLE = bool(_RUNVSAGENT_ENDPOINT)
_RUNVSAGENT_IMPORT_ERROR = None if _RUNVSAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RunVSAgent adapter"
)


_logger = logging.getLogger("oktimas.runvsagent")


def is_runvsagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUNVSAGENT_AVAILABLE


def runvsagent_memory_add(text: str, namespace: str = "runvsagent") -> str:
    """Store a note in the OKTIMAS memory layer under the RunVSAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def runvsagent_memory_search(query: str, namespace: str = "runvsagent", k: int = 3) -> list:
    """Search OKTIMAS memory for RunVSAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def runvsagent_get_info() -> dict:
    """Return RunVSAgent integration info for discovery/registry."""
    return {
        "name": "RunVSAgent",
        "repo": "https://github.com/wecode-ai/RunVSAgent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _RUNVSAGENT_AVAILABLE,
        "load_error": _RUNVSAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_runvsagent_available",
            "runvsagent_memory_add",
            "runvsagent_memory_search",
        ],
    }


__all__ = [
    "is_runvsagent_available",
    "runvsagent_memory_add",
    "runvsagent_memory_search",
    "runvsagent_get_info",
]

if _RUNVSAGENT_AVAILABLE:
    _logger.info("RunVSAgent adapter configured")
else:
    _logger.debug("RunVSAgent adapter not configured")
