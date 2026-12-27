"""aichat integration for OKTIMAS.

aichat (Apache-2.0) [35] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sigoden/aichat

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AICHAT_URL',)
_AICHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AICHAT_ENDPOINT = _val
        break
_AICHAT_AVAILABLE = bool(_AICHAT_ENDPOINT)
_AICHAT_IMPORT_ERROR = None if _AICHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the aichat adapter"
)


_logger = logging.getLogger("oktimas.aichat")


def is_aichat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AICHAT_AVAILABLE


def aichat_memory_add(text: str, namespace: str = "aichat") -> str:
    """Store a note in the OKTIMAS memory layer under the aichat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aichat_memory_search(query: str, namespace: str = "aichat", k: int = 3) -> list:
    """Search OKTIMAS memory for aichat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aichat_get_info() -> dict:
    """Return aichat integration info for discovery/registry."""
    return {
        "name": "aichat",
        "repo": "https://github.com/sigoden/aichat",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AICHAT_AVAILABLE,
        "load_error": _AICHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aichat_available",
            "aichat_memory_add",
            "aichat_memory_search",
        ],
    }


__all__ = [
    "is_aichat_available",
    "aichat_memory_add",
    "aichat_memory_search",
    "aichat_get_info",
]

if _AICHAT_AVAILABLE:
    _logger.info("aichat adapter configured")
else:
    _logger.debug("aichat adapter not configured")
