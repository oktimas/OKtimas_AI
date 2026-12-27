"""mini agi integration for OKTIMAS.

mini agi (MIT) [56] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/muellerberndt/mini-agi

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINI_AGI_URL',)
_MINI_AGI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINI_AGI_ENDPOINT = _val
        break
_MINI_AGI_AVAILABLE = bool(_MINI_AGI_ENDPOINT)
_MINI_AGI_IMPORT_ERROR = None if _MINI_AGI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mini agi adapter"
)


_logger = logging.getLogger("oktimas.mini_agi")


def is_mini_agi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINI_AGI_AVAILABLE


def mini_agi_memory_add(text: str, namespace: str = "mini_agi") -> str:
    """Store a note in the OKTIMAS memory layer under the mini agi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mini_agi_memory_search(query: str, namespace: str = "mini_agi", k: int = 3) -> list:
    """Search OKTIMAS memory for mini agi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mini_agi_get_info() -> dict:
    """Return mini agi integration info for discovery/registry."""
    return {
        "name": "mini agi",
        "repo": "https://github.com/muellerberndt/mini-agi",
        "license": "MIT",
        "kind": "adapter",
        "available": _MINI_AGI_AVAILABLE,
        "load_error": _MINI_AGI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mini_agi_available",
            "mini_agi_memory_add",
            "mini_agi_memory_search",
        ],
    }


__all__ = [
    "is_mini_agi_available",
    "mini_agi_memory_add",
    "mini_agi_memory_search",
    "mini_agi_get_info",
]

if _MINI_AGI_AVAILABLE:
    _logger.info("mini agi adapter configured")
else:
    _logger.debug("mini agi adapter not configured")
