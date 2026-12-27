"""claudian integration for OKTIMAS.

claudian (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/YishenTu/claudian

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDIAN_URL',)
_CLAUDIAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDIAN_ENDPOINT = _val
        break
_CLAUDIAN_AVAILABLE = bool(_CLAUDIAN_ENDPOINT)
_CLAUDIAN_IMPORT_ERROR = None if _CLAUDIAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claudian adapter"
)


_logger = logging.getLogger("oktimas.claudian")


def is_claudian_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDIAN_AVAILABLE


def claudian_memory_add(text: str, namespace: str = "claudian") -> str:
    """Store a note in the OKTIMAS memory layer under the claudian namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claudian_memory_search(query: str, namespace: str = "claudian", k: int = 3) -> list:
    """Search OKTIMAS memory for claudian notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claudian_get_info() -> dict:
    """Return claudian integration info for discovery/registry."""
    return {
        "name": "claudian",
        "repo": "https://github.com/YishenTu/claudian",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDIAN_AVAILABLE,
        "load_error": _CLAUDIAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claudian_available",
            "claudian_memory_add",
            "claudian_memory_search",
        ],
    }


__all__ = [
    "is_claudian_available",
    "claudian_memory_add",
    "claudian_memory_search",
    "claudian_get_info",
]

if _CLAUDIAN_AVAILABLE:
    _logger.info("claudian adapter configured")
else:
    _logger.debug("claudian adapter not configured")
