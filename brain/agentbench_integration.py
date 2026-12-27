"""agentbench integration for OKTIMAS.

agentbench (unverified) [1521] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/THUDM/AgentBench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AGENTBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTBENCH_ENDPOINT = _val
        break
_AGENTBENCH_AVAILABLE = bool(_AGENTBENCH_ENDPOINT)
_AGENTBENCH_IMPORT_ERROR = None if _AGENTBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentbench adapter"
)


_logger = logging.getLogger("oktimas.agentbench")


def is_agentbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTBENCH_AVAILABLE


def agentbench_memory_add(text: str, namespace: str = "agentbench") -> str:
    """Store a note in the OKTIMAS memory layer under the agentbench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentbench_memory_search(query: str, namespace: str = "agentbench", k: int = 3) -> list:
    """Search OKTIMAS memory for agentbench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentbench_get_info() -> dict:
    """Return agentbench integration info for discovery/registry."""
    return {
        "name": "agentbench",
        "repo": "https://github.com/THUDM/AgentBench",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTBENCH_AVAILABLE,
        "load_error": _AGENTBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentbench_available",
            "agentbench_memory_add",
            "agentbench_memory_search",
        ],
    }


__all__ = [
    "is_agentbench_available",
    "agentbench_memory_add",
    "agentbench_memory_search",
    "agentbench_get_info",
]

if _AGENTBENCH_AVAILABLE:
    _logger.info("agentbench adapter configured")
else:
    _logger.debug("agentbench adapter not configured")
