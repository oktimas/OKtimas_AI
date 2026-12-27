"""graphify integration for OKTIMAS.

graphify (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/graphify-labs/graphify

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAPHIFY_LABS_GRAPHIFY_URL',)
_GRAPHIFY_LABS_GRAPHIFY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAPHIFY_LABS_GRAPHIFY_ENDPOINT = _val
        break
_GRAPHIFY_LABS_GRAPHIFY_AVAILABLE = bool(_GRAPHIFY_LABS_GRAPHIFY_ENDPOINT)
_GRAPHIFY_LABS_GRAPHIFY_IMPORT_ERROR = None if _GRAPHIFY_LABS_GRAPHIFY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the graphify adapter"
)


_logger = logging.getLogger("oktimas.graphify_labs_graphify")


def is_graphify_labs_graphify_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAPHIFY_LABS_GRAPHIFY_AVAILABLE


def graphify_labs_graphify_memory_add(text: str, namespace: str = "graphify_labs_graphify") -> str:
    """Store a note in the OKTIMAS memory layer under the graphify namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def graphify_labs_graphify_memory_search(query: str, namespace: str = "graphify_labs_graphify", k: int = 3) -> list:
    """Search OKTIMAS memory for graphify notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def graphify_labs_graphify_get_info() -> dict:
    """Return graphify integration info for discovery/registry."""
    return {
        "name": "graphify",
        "repo": "https://github.com/graphify-labs/graphify",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GRAPHIFY_LABS_GRAPHIFY_AVAILABLE,
        "load_error": _GRAPHIFY_LABS_GRAPHIFY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_graphify_labs_graphify_available",
            "graphify_labs_graphify_memory_add",
            "graphify_labs_graphify_memory_search",
        ],
    }


__all__ = [
    "is_graphify_labs_graphify_available",
    "graphify_labs_graphify_memory_add",
    "graphify_labs_graphify_memory_search",
    "graphify_labs_graphify_get_info",
]

if _GRAPHIFY_LABS_GRAPHIFY_AVAILABLE:
    _logger.info("graphify adapter configured")
else:
    _logger.debug("graphify adapter not configured")
