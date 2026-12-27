"""aisheets integration for OKTIMAS.

aisheets (Apache-2.0) [134] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/aisheets

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AISHEETS_URL',)
_AISHEETS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AISHEETS_ENDPOINT = _val
        break
_AISHEETS_AVAILABLE = bool(_AISHEETS_ENDPOINT)
_AISHEETS_IMPORT_ERROR = None if _AISHEETS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the aisheets adapter"
)


_logger = logging.getLogger("oktimas.aisheets")


def is_aisheets_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AISHEETS_AVAILABLE


def aisheets_memory_add(text: str, namespace: str = "aisheets") -> str:
    """Store a note in the OKTIMAS memory layer under the aisheets namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aisheets_memory_search(query: str, namespace: str = "aisheets", k: int = 3) -> list:
    """Search OKTIMAS memory for aisheets notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aisheets_get_info() -> dict:
    """Return aisheets integration info for discovery/registry."""
    return {
        "name": "aisheets",
        "repo": "https://github.com/huggingface/aisheets",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AISHEETS_AVAILABLE,
        "load_error": _AISHEETS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aisheets_available",
            "aisheets_memory_add",
            "aisheets_memory_search",
        ],
    }


__all__ = [
    "is_aisheets_available",
    "aisheets_memory_add",
    "aisheets_memory_search",
    "aisheets_get_info",
]

if _AISHEETS_AVAILABLE:
    _logger.info("aisheets adapter configured")
else:
    _logger.debug("aisheets adapter not configured")
