"""Trail-Code integration for OKTIMAS.

Trail-Code (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trailhq/trail-code

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRAILHQ_TRAIL_CODE_URL',)
_TRAILHQ_TRAIL_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRAILHQ_TRAIL_CODE_ENDPOINT = _val
        break
_TRAILHQ_TRAIL_CODE_AVAILABLE = bool(_TRAILHQ_TRAIL_CODE_ENDPOINT)
_TRAILHQ_TRAIL_CODE_IMPORT_ERROR = None if _TRAILHQ_TRAIL_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Trail-Code adapter"
)


_logger = logging.getLogger("oktimas.trailhq_trail_code")


def is_trailhq_trail_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRAILHQ_TRAIL_CODE_AVAILABLE


def trailhq_trail_code_memory_add(text: str, namespace: str = "trailhq_trail_code") -> str:
    """Store a note in the OKTIMAS memory layer under the Trail-Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trailhq_trail_code_memory_search(query: str, namespace: str = "trailhq_trail_code", k: int = 3) -> list:
    """Search OKTIMAS memory for Trail-Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trailhq_trail_code_get_info() -> dict:
    """Return Trail-Code integration info for discovery/registry."""
    return {
        "name": "Trail-Code",
        "repo": "https://github.com/trailhq/trail-code",
        "license": "MIT",
        "kind": "adapter",
        "available": _TRAILHQ_TRAIL_CODE_AVAILABLE,
        "load_error": _TRAILHQ_TRAIL_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trailhq_trail_code_available",
            "trailhq_trail_code_memory_add",
            "trailhq_trail_code_memory_search",
        ],
    }


__all__ = [
    "is_trailhq_trail_code_available",
    "trailhq_trail_code_memory_add",
    "trailhq_trail_code_memory_search",
    "trailhq_trail_code_get_info",
]

if _TRAILHQ_TRAIL_CODE_AVAILABLE:
    _logger.info("Trail-Code adapter configured")
else:
    _logger.debug("Trail-Code adapter not configured")
