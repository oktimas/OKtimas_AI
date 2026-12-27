"""OpenExecutive integration for OKTIMAS.

OpenExecutive (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ForeactLabs/OpenExecutive

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENEXECUTIVE_URL',)
_OPENEXECUTIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENEXECUTIVE_ENDPOINT = _val
        break
_OPENEXECUTIVE_AVAILABLE = bool(_OPENEXECUTIVE_ENDPOINT)
_OPENEXECUTIVE_IMPORT_ERROR = None if _OPENEXECUTIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenExecutive adapter"
)


_logger = logging.getLogger("oktimas.openexecutive")


def is_openexecutive_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENEXECUTIVE_AVAILABLE


def openexecutive_memory_add(text: str, namespace: str = "openexecutive") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenExecutive namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openexecutive_memory_search(query: str, namespace: str = "openexecutive", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenExecutive notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openexecutive_get_info() -> dict:
    """Return OpenExecutive integration info for discovery/registry."""
    return {
        "name": "OpenExecutive",
        "repo": "https://github.com/ForeactLabs/OpenExecutive",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENEXECUTIVE_AVAILABLE,
        "load_error": _OPENEXECUTIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openexecutive_available",
            "openexecutive_memory_add",
            "openexecutive_memory_search",
        ],
    }


__all__ = [
    "is_openexecutive_available",
    "openexecutive_memory_add",
    "openexecutive_memory_search",
    "openexecutive_get_info",
]

if _OPENEXECUTIVE_AVAILABLE:
    _logger.info("OpenExecutive adapter configured")
else:
    _logger.debug("OpenExecutive adapter not configured")
