"""developer integration for OKTIMAS.

developer (MIT) [74] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/smol-ai/developer

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEVELOPER_URL',)
_DEVELOPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEVELOPER_ENDPOINT = _val
        break
_DEVELOPER_AVAILABLE = bool(_DEVELOPER_ENDPOINT)
_DEVELOPER_IMPORT_ERROR = None if _DEVELOPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the developer adapter"
)


_logger = logging.getLogger("oktimas.developer")


def is_developer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEVELOPER_AVAILABLE


def developer_memory_add(text: str, namespace: str = "developer") -> str:
    """Store a note in the OKTIMAS memory layer under the developer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def developer_memory_search(query: str, namespace: str = "developer", k: int = 3) -> list:
    """Search OKTIMAS memory for developer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def developer_get_info() -> dict:
    """Return developer integration info for discovery/registry."""
    return {
        "name": "developer",
        "repo": "https://github.com/smol-ai/developer",
        "license": "MIT",
        "kind": "adapter",
        "available": _DEVELOPER_AVAILABLE,
        "load_error": _DEVELOPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_developer_available",
            "developer_memory_add",
            "developer_memory_search",
        ],
    }


__all__ = [
    "is_developer_available",
    "developer_memory_add",
    "developer_memory_search",
    "developer_get_info",
]

if _DEVELOPER_AVAILABLE:
    _logger.info("developer adapter configured")
else:
    _logger.debug("developer adapter not configured")
