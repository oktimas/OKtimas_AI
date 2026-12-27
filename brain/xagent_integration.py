"""XAgent integration for OKTIMAS.

XAgent (Apache-2.0) [B6] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenBMB/XAgent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XAGENT_DIR',)
_XAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XAGENT_ENDPOINT = _val
        break
_XAGENT_AVAILABLE = bool(_XAGENT_ENDPOINT)
_XAGENT_IMPORT_ERROR = None if _XAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the XAgent adapter"
)


_logger = logging.getLogger("oktimas.xagent")


def is_xagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XAGENT_AVAILABLE


def xagent_memory_add(text: str, namespace: str = "xagent") -> str:
    """Store a note in the OKTIMAS memory layer under the XAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xagent_memory_search(query: str, namespace: str = "xagent", k: int = 3) -> list:
    """Search OKTIMAS memory for XAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xagent_get_info() -> dict:
    """Return XAgent integration info for discovery/registry."""
    return {
        "name": "XAgent",
        "repo": "https://github.com/OpenBMB/XAgent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _XAGENT_AVAILABLE,
        "load_error": _XAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xagent_available",
            "xagent_memory_add",
            "xagent_memory_search",
        ],
    }


__all__ = [
    "is_xagent_available",
    "xagent_memory_add",
    "xagent_memory_search",
    "xagent_get_info",
]

if _XAGENT_AVAILABLE:
    _logger.info("XAgent adapter configured")
else:
    _logger.debug("XAgent adapter not configured")
