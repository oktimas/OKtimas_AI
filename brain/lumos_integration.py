"""lumos integration for OKTIMAS.

lumos (MIT) [152] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/allenai/lumos

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LUMOS_URL',)
_LUMOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LUMOS_ENDPOINT = _val
        break
_LUMOS_AVAILABLE = bool(_LUMOS_ENDPOINT)
_LUMOS_IMPORT_ERROR = None if _LUMOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lumos adapter"
)


_logger = logging.getLogger("oktimas.lumos")


def is_lumos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LUMOS_AVAILABLE


def lumos_memory_add(text: str, namespace: str = "lumos") -> str:
    """Store a note in the OKTIMAS memory layer under the lumos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lumos_memory_search(query: str, namespace: str = "lumos", k: int = 3) -> list:
    """Search OKTIMAS memory for lumos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lumos_get_info() -> dict:
    """Return lumos integration info for discovery/registry."""
    return {
        "name": "lumos",
        "repo": "https://github.com/allenai/lumos",
        "license": "MIT",
        "kind": "adapter",
        "available": _LUMOS_AVAILABLE,
        "load_error": _LUMOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lumos_available",
            "lumos_memory_add",
            "lumos_memory_search",
        ],
    }


__all__ = [
    "is_lumos_available",
    "lumos_memory_add",
    "lumos_memory_search",
    "lumos_get_info",
]

if _LUMOS_AVAILABLE:
    _logger.info("lumos adapter configured")
else:
    _logger.debug("lumos adapter not configured")
