"""ClawX integration for OKTIMAS.

ClawX (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/valuecell-ai/clawx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAWX_URL',)
_CLAWX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAWX_ENDPOINT = _val
        break
_CLAWX_AVAILABLE = bool(_CLAWX_ENDPOINT)
_CLAWX_IMPORT_ERROR = None if _CLAWX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ClawX adapter"
)


_logger = logging.getLogger("oktimas.clawx")


def is_clawx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAWX_AVAILABLE


def clawx_memory_add(text: str, namespace: str = "clawx") -> str:
    """Store a note in the OKTIMAS memory layer under the ClawX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clawx_memory_search(query: str, namespace: str = "clawx", k: int = 3) -> list:
    """Search OKTIMAS memory for ClawX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clawx_get_info() -> dict:
    """Return ClawX integration info for discovery/registry."""
    return {
        "name": "ClawX",
        "repo": "https://github.com/valuecell-ai/clawx",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAWX_AVAILABLE,
        "load_error": _CLAWX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clawx_available",
            "clawx_memory_add",
            "clawx_memory_search",
        ],
    }


__all__ = [
    "is_clawx_available",
    "clawx_memory_add",
    "clawx_memory_search",
    "clawx_get_info",
]

if _CLAWX_AVAILABLE:
    _logger.info("ClawX adapter configured")
else:
    _logger.debug("ClawX adapter not configured")
