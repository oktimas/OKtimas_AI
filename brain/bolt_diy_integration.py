"""bolt.diy integration for OKTIMAS.

bolt.diy (unverified) [462] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stackblitz-labs/bolt.diy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BOLT_DIY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOLT_DIY_ENDPOINT = _val
        break
_BOLT_DIY_AVAILABLE = bool(_BOLT_DIY_ENDPOINT)
_BOLT_DIY_IMPORT_ERROR = None if _BOLT_DIY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bolt.diy adapter"
)


_logger = logging.getLogger("oktimas.bolt_diy")


def is_bolt_diy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOLT_DIY_AVAILABLE


def bolt_diy_memory_add(text: str, namespace: str = "bolt_diy") -> str:
    """Store a note in the OKTIMAS memory layer under the bolt.diy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bolt_diy_memory_search(query: str, namespace: str = "bolt_diy", k: int = 3) -> list:
    """Search OKTIMAS memory for bolt.diy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bolt_diy_get_info() -> dict:
    """Return bolt.diy integration info for discovery/registry."""
    return {
        "name": "bolt.diy",
        "repo": "https://github.com/stackblitz-labs/bolt.diy",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOLT_DIY_AVAILABLE,
        "load_error": _BOLT_DIY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bolt_diy_available",
            "bolt_diy_memory_add",
            "bolt_diy_memory_search",
        ],
    }


__all__ = [
    "is_bolt_diy_available",
    "bolt_diy_memory_add",
    "bolt_diy_memory_search",
    "bolt_diy_get_info",
]

if _BOLT_DIY_AVAILABLE:
    _logger.info("bolt.diy adapter configured")
else:
    _logger.debug("bolt.diy adapter not configured")
