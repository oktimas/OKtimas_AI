"""LEAN integration for OKTIMAS.

QuantConnect LEAN engine (C#/.NET); CLI or local API bridge.
https://github.com/QuantConnect/Lean

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEAN_API_URL',)
_LEAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEAN_ENDPOINT = _val
        break
_LEAN_AVAILABLE = bool(_LEAN_ENDPOINT)
_LEAN_IMPORT_ERROR = None if _LEAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LEAN adapter"
)


_logger = logging.getLogger("oktimas.lean")


def is_lean_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEAN_AVAILABLE


def lean_memory_add(text: str, namespace: str = "lean") -> str:
    """Store a note in the OKTIMAS memory layer under the LEAN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lean_memory_search(query: str, namespace: str = "lean", k: int = 3) -> list:
    """Search OKTIMAS memory for LEAN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lean_get_info() -> dict:
    """Return LEAN integration info for discovery/registry."""
    return {
        "name": "LEAN",
        "repo": "https://github.com/QuantConnect/Lean",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LEAN_AVAILABLE,
        "load_error": _LEAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lean_available",
            "lean_memory_add",
            "lean_memory_search",
        ],
    }


__all__ = [
    "is_lean_available",
    "lean_memory_add",
    "lean_memory_search",
    "lean_get_info",
]

if _LEAN_AVAILABLE:
    _logger.info("LEAN adapter configured")
else:
    _logger.debug("LEAN adapter not configured")
