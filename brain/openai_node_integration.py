"""OpenAI Node integration for OKTIMAS.

OpenAI Node (Apache-2.0) [B103] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openai/openai-node

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENAI_NODE_DIR',)
_OPENAI_NODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENAI_NODE_ENDPOINT = _val
        break
_OPENAI_NODE_AVAILABLE = bool(_OPENAI_NODE_ENDPOINT)
_OPENAI_NODE_IMPORT_ERROR = None if _OPENAI_NODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenAI Node adapter"
)


_logger = logging.getLogger("oktimas.openai_node")


def is_openai_node_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENAI_NODE_AVAILABLE


def openai_node_memory_add(text: str, namespace: str = "openai_node") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAI Node namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openai_node_memory_search(query: str, namespace: str = "openai_node", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAI Node notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openai_node_get_info() -> dict:
    """Return OpenAI Node integration info for discovery/registry."""
    return {
        "name": "OpenAI Node",
        "repo": "https://github.com/openai/openai-node",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENAI_NODE_AVAILABLE,
        "load_error": _OPENAI_NODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openai_node_available",
            "openai_node_memory_add",
            "openai_node_memory_search",
        ],
    }


__all__ = [
    "is_openai_node_available",
    "openai_node_memory_add",
    "openai_node_memory_search",
    "openai_node_get_info",
]

if _OPENAI_NODE_AVAILABLE:
    _logger.info("OpenAI Node adapter configured")
else:
    _logger.debug("OpenAI Node adapter not configured")
