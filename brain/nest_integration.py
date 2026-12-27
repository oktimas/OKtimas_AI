"""NestJS integration for OKTIMAS.

NestJS (unverified) [506] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nestjs/nest

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NEST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEST_ENDPOINT = _val
        break
_NEST_AVAILABLE = bool(_NEST_ENDPOINT)
_NEST_IMPORT_ERROR = None if _NEST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NestJS adapter"
)


_logger = logging.getLogger("oktimas.nest")


def is_nest_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEST_AVAILABLE


def nest_memory_add(text: str, namespace: str = "nest") -> str:
    """Store a note in the OKTIMAS memory layer under the NestJS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nest_memory_search(query: str, namespace: str = "nest", k: int = 3) -> list:
    """Search OKTIMAS memory for NestJS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nest_get_info() -> dict:
    """Return NestJS integration info for discovery/registry."""
    return {
        "name": "NestJS",
        "repo": "https://github.com/nestjs/nest",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEST_AVAILABLE,
        "load_error": _NEST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nest_available",
            "nest_memory_add",
            "nest_memory_search",
        ],
    }


__all__ = [
    "is_nest_available",
    "nest_memory_add",
    "nest_memory_search",
    "nest_get_info",
]

if _NEST_AVAILABLE:
    _logger.info("NestJS adapter configured")
else:
    _logger.debug("NestJS adapter not configured")
