"""CogAgent integration for OKTIMAS.

CogAgent (Apache-2.0) [B68] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/THUDM/CogAgent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COGAGENT_DIR',)
_COGAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COGAGENT_ENDPOINT = _val
        break
_COGAGENT_AVAILABLE = bool(_COGAGENT_ENDPOINT)
_COGAGENT_IMPORT_ERROR = None if _COGAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CogAgent adapter"
)


_logger = logging.getLogger("oktimas.cogagent")


def is_cogagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COGAGENT_AVAILABLE


def cogagent_memory_add(text: str, namespace: str = "cogagent") -> str:
    """Store a note in the OKTIMAS memory layer under the CogAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cogagent_memory_search(query: str, namespace: str = "cogagent", k: int = 3) -> list:
    """Search OKTIMAS memory for CogAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cogagent_get_info() -> dict:
    """Return CogAgent integration info for discovery/registry."""
    return {
        "name": "CogAgent",
        "repo": "https://github.com/THUDM/CogAgent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _COGAGENT_AVAILABLE,
        "load_error": _COGAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cogagent_available",
            "cogagent_memory_add",
            "cogagent_memory_search",
        ],
    }


__all__ = [
    "is_cogagent_available",
    "cogagent_memory_add",
    "cogagent_memory_search",
    "cogagent_get_info",
]

if _COGAGENT_AVAILABLE:
    _logger.info("CogAgent adapter configured")
else:
    _logger.debug("CogAgent adapter not configured")
