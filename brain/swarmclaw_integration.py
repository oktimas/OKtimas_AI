"""swarmclaw integration for OKTIMAS.

swarmclaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/swarmclawai/swarmclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SWARMCLAW_URL',)
_SWARMCLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SWARMCLAW_ENDPOINT = _val
        break
_SWARMCLAW_AVAILABLE = bool(_SWARMCLAW_ENDPOINT)
_SWARMCLAW_IMPORT_ERROR = None if _SWARMCLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the swarmclaw adapter"
)


_logger = logging.getLogger("oktimas.swarmclaw")


def is_swarmclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SWARMCLAW_AVAILABLE


def swarmclaw_memory_add(text: str, namespace: str = "swarmclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the swarmclaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swarmclaw_memory_search(query: str, namespace: str = "swarmclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for swarmclaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def swarmclaw_get_info() -> dict:
    """Return swarmclaw integration info for discovery/registry."""
    return {
        "name": "swarmclaw",
        "repo": "https://github.com/swarmclawai/swarmclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _SWARMCLAW_AVAILABLE,
        "load_error": _SWARMCLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_swarmclaw_available",
            "swarmclaw_memory_add",
            "swarmclaw_memory_search",
        ],
    }


__all__ = [
    "is_swarmclaw_available",
    "swarmclaw_memory_add",
    "swarmclaw_memory_search",
    "swarmclaw_get_info",
]

if _SWARMCLAW_AVAILABLE:
    _logger.info("swarmclaw adapter configured")
else:
    _logger.debug("swarmclaw adapter not configured")
