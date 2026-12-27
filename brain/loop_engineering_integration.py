"""loop-engineering integration for OKTIMAS.

loop-engineering (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cobusgreyling/loop-engineering

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOOP_ENGINEERING_URL',)
_LOOP_ENGINEERING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOOP_ENGINEERING_ENDPOINT = _val
        break
_LOOP_ENGINEERING_AVAILABLE = bool(_LOOP_ENGINEERING_ENDPOINT)
_LOOP_ENGINEERING_IMPORT_ERROR = None if _LOOP_ENGINEERING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the loop-engineering adapter"
)


_logger = logging.getLogger("oktimas.loop_engineering")


def is_loop_engineering_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOOP_ENGINEERING_AVAILABLE


def loop_engineering_memory_add(text: str, namespace: str = "loop_engineering") -> str:
    """Store a note in the OKTIMAS memory layer under the loop-engineering namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def loop_engineering_memory_search(query: str, namespace: str = "loop_engineering", k: int = 3) -> list:
    """Search OKTIMAS memory for loop-engineering notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def loop_engineering_get_info() -> dict:
    """Return loop-engineering integration info for discovery/registry."""
    return {
        "name": "loop-engineering",
        "repo": "https://github.com/cobusgreyling/loop-engineering",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOOP_ENGINEERING_AVAILABLE,
        "load_error": _LOOP_ENGINEERING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_loop_engineering_available",
            "loop_engineering_memory_add",
            "loop_engineering_memory_search",
        ],
    }


__all__ = [
    "is_loop_engineering_available",
    "loop_engineering_memory_add",
    "loop_engineering_memory_search",
    "loop_engineering_get_info",
]

if _LOOP_ENGINEERING_AVAILABLE:
    _logger.info("loop-engineering adapter configured")
else:
    _logger.debug("loop-engineering adapter not configured")
