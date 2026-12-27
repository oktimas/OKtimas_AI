"""D3 integration for OKTIMAS.

D3 (ISC) [B312] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/d3/d3

License: ISC. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('D3_DIR',)
_D3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _D3_ENDPOINT = _val
        break
_D3_AVAILABLE = bool(_D3_ENDPOINT)
_D3_IMPORT_ERROR = None if _D3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the D3 adapter"
)


_logger = logging.getLogger("oktimas.d3")


def is_d3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _D3_AVAILABLE


def d3_memory_add(text: str, namespace: str = "d3") -> str:
    """Store a note in the OKTIMAS memory layer under the D3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def d3_memory_search(query: str, namespace: str = "d3", k: int = 3) -> list:
    """Search OKTIMAS memory for D3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def d3_get_info() -> dict:
    """Return D3 integration info for discovery/registry."""
    return {
        "name": "D3",
        "repo": "https://github.com/d3/d3",
        "license": "ISC",
        "kind": "adapter",
        "available": _D3_AVAILABLE,
        "load_error": _D3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_d3_available",
            "d3_memory_add",
            "d3_memory_search",
        ],
    }


__all__ = [
    "is_d3_available",
    "d3_memory_add",
    "d3_memory_search",
    "d3_get_info",
]

if _D3_AVAILABLE:
    _logger.info("D3 adapter configured")
else:
    _logger.debug("D3 adapter not configured")
