"""Trail-Code integration for OKTIMAS.

Trail-Code (MIT) [31] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trailhq/Trail-Code

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRAIL_CODE_URL',)
_TRAIL_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRAIL_CODE_ENDPOINT = _val
        break
_TRAIL_CODE_AVAILABLE = bool(_TRAIL_CODE_ENDPOINT)
_TRAIL_CODE_IMPORT_ERROR = None if _TRAIL_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Trail-Code adapter"
)


_logger = logging.getLogger("oktimas.trail_code")


def is_trail_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRAIL_CODE_AVAILABLE


def trail_code_memory_add(text: str, namespace: str = "trail_code") -> str:
    """Store a note in the OKTIMAS memory layer under the Trail-Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trail_code_memory_search(query: str, namespace: str = "trail_code", k: int = 3) -> list:
    """Search OKTIMAS memory for Trail-Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trail_code_get_info() -> dict:
    """Return Trail-Code integration info for discovery/registry."""
    return {
        "name": "Trail-Code",
        "repo": "https://github.com/trailhq/Trail-Code",
        "license": "MIT",
        "kind": "adapter",
        "available": _TRAIL_CODE_AVAILABLE,
        "load_error": _TRAIL_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trail_code_available",
            "trail_code_memory_add",
            "trail_code_memory_search",
        ],
    }


__all__ = [
    "is_trail_code_available",
    "trail_code_memory_add",
    "trail_code_memory_search",
    "trail_code_get_info",
]

if _TRAIL_CODE_AVAILABLE:
    _logger.info("Trail-Code adapter configured")
else:
    _logger.debug("Trail-Code adapter not configured")
