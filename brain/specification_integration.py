"""modelcontextprotocol/specification integration for OKTIMAS.

modelcontextprotocol/specification (unverified) [1215] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/modelcontextprotocol

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SPECIFICATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPECIFICATION_ENDPOINT = _val
        break
_SPECIFICATION_AVAILABLE = bool(_SPECIFICATION_ENDPOINT)
_SPECIFICATION_IMPORT_ERROR = None if _SPECIFICATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the modelcontextprotocol/specification adapter"
)


_logger = logging.getLogger("oktimas.specification")


def is_specification_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPECIFICATION_AVAILABLE


def specification_memory_add(text: str, namespace: str = "specification") -> str:
    """Store a note in the OKTIMAS memory layer under the modelcontextprotocol/specification namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def specification_memory_search(query: str, namespace: str = "specification", k: int = 3) -> list:
    """Search OKTIMAS memory for modelcontextprotocol/specification notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def specification_get_info() -> dict:
    """Return modelcontextprotocol/specification integration info for discovery/registry."""
    return {
        "name": "modelcontextprotocol/specification",
        "repo": "https://github.com/modelcontextprotocol/modelcontextprotocol",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPECIFICATION_AVAILABLE,
        "load_error": _SPECIFICATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_specification_available",
            "specification_memory_add",
            "specification_memory_search",
        ],
    }


__all__ = [
    "is_specification_available",
    "specification_memory_add",
    "specification_memory_search",
    "specification_get_info",
]

if _SPECIFICATION_AVAILABLE:
    _logger.info("modelcontextprotocol/specification adapter configured")
else:
    _logger.debug("modelcontextprotocol/specification adapter not configured")
