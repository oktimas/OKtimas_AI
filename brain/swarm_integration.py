"""swarm integration for OKTIMAS.

swarm (unverified) [1433] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openai/swarm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SWARM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SWARM_ENDPOINT = _val
        break
_SWARM_AVAILABLE = bool(_SWARM_ENDPOINT)
_SWARM_IMPORT_ERROR = None if _SWARM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the swarm adapter"
)


_logger = logging.getLogger("oktimas.swarm")


def is_swarm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SWARM_AVAILABLE


def swarm_memory_add(text: str, namespace: str = "swarm") -> str:
    """Store a note in the OKTIMAS memory layer under the swarm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swarm_memory_search(query: str, namespace: str = "swarm", k: int = 3) -> list:
    """Search OKTIMAS memory for swarm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def swarm_get_info() -> dict:
    """Return swarm integration info for discovery/registry."""
    return {
        "name": "swarm",
        "repo": "https://github.com/openai/swarm",
        "license": "unverified",
        "kind": "adapter",
        "available": _SWARM_AVAILABLE,
        "load_error": _SWARM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_swarm_available",
            "swarm_memory_add",
            "swarm_memory_search",
        ],
    }


__all__ = [
    "is_swarm_available",
    "swarm_memory_add",
    "swarm_memory_search",
    "swarm_get_info",
]

if _SWARM_AVAILABLE:
    _logger.info("swarm adapter configured")
else:
    _logger.debug("swarm adapter not configured")
