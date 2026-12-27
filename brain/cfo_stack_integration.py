"""cfo-stack integration for OKTIMAS.

cfo-stack (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MikeChongCan/cfo-stack

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CFO_STACK_URL',)
_CFO_STACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CFO_STACK_ENDPOINT = _val
        break
_CFO_STACK_AVAILABLE = bool(_CFO_STACK_ENDPOINT)
_CFO_STACK_IMPORT_ERROR = None if _CFO_STACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cfo-stack adapter"
)


_logger = logging.getLogger("oktimas.cfo_stack")


def is_cfo_stack_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CFO_STACK_AVAILABLE


def cfo_stack_memory_add(text: str, namespace: str = "cfo_stack") -> str:
    """Store a note in the OKTIMAS memory layer under the cfo-stack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cfo_stack_memory_search(query: str, namespace: str = "cfo_stack", k: int = 3) -> list:
    """Search OKTIMAS memory for cfo-stack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cfo_stack_get_info() -> dict:
    """Return cfo-stack integration info for discovery/registry."""
    return {
        "name": "cfo-stack",
        "repo": "https://github.com/MikeChongCan/cfo-stack",
        "license": "unverified",
        "kind": "adapter",
        "available": _CFO_STACK_AVAILABLE,
        "load_error": _CFO_STACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cfo_stack_available",
            "cfo_stack_memory_add",
            "cfo_stack_memory_search",
        ],
    }


__all__ = [
    "is_cfo_stack_available",
    "cfo_stack_memory_add",
    "cfo_stack_memory_search",
    "cfo_stack_get_info",
]

if _CFO_STACK_AVAILABLE:
    _logger.info("cfo-stack adapter configured")
else:
    _logger.debug("cfo-stack adapter not configured")
