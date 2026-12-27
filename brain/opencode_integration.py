"""OpenCode integration for OKTIMAS.

OpenCode (unverified) [457] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anomalyco/opencode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCODE_ENDPOINT = _val
        break
_OPENCODE_AVAILABLE = bool(_OPENCODE_ENDPOINT)
_OPENCODE_IMPORT_ERROR = None if _OPENCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCode adapter"
)


_logger = logging.getLogger("oktimas.opencode")


def is_opencode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCODE_AVAILABLE


def opencode_memory_add(text: str, namespace: str = "opencode") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencode_memory_search(query: str, namespace: str = "opencode", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencode_get_info() -> dict:
    """Return OpenCode integration info for discovery/registry."""
    return {
        "name": "OpenCode",
        "repo": "https://github.com/anomalyco/opencode",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCODE_AVAILABLE,
        "load_error": _OPENCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencode_available",
            "opencode_memory_add",
            "opencode_memory_search",
        ],
    }


__all__ = [
    "is_opencode_available",
    "opencode_memory_add",
    "opencode_memory_search",
    "opencode_get_info",
]

if _OPENCODE_AVAILABLE:
    _logger.info("OpenCode adapter configured")
else:
    _logger.debug("OpenCode adapter not configured")
