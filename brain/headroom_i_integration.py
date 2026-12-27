"""headroom integration for OKTIMAS.

headroom (Apache-2.0) [31] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/headroomlabs-ai/headroom

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEADROOM_I_URL',)
_HEADROOM_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEADROOM_I_ENDPOINT = _val
        break
_HEADROOM_I_AVAILABLE = bool(_HEADROOM_I_ENDPOINT)
_HEADROOM_I_IMPORT_ERROR = None if _HEADROOM_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the headroom adapter"
)


_logger = logging.getLogger("oktimas.headroom_i")


def is_headroom_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEADROOM_I_AVAILABLE


def headroom_i_memory_add(text: str, namespace: str = "headroom_i") -> str:
    """Store a note in the OKTIMAS memory layer under the headroom namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def headroom_i_memory_search(query: str, namespace: str = "headroom_i", k: int = 3) -> list:
    """Search OKTIMAS memory for headroom notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def headroom_i_get_info() -> dict:
    """Return headroom integration info for discovery/registry."""
    return {
        "name": "headroom",
        "repo": "https://github.com/headroomlabs-ai/headroom",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HEADROOM_I_AVAILABLE,
        "load_error": _HEADROOM_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_headroom_i_available",
            "headroom_i_memory_add",
            "headroom_i_memory_search",
        ],
    }


__all__ = [
    "is_headroom_i_available",
    "headroom_i_memory_add",
    "headroom_i_memory_search",
    "headroom_i_get_info",
]

if _HEADROOM_I_AVAILABLE:
    _logger.info("headroom adapter configured")
else:
    _logger.debug("headroom adapter not configured")
