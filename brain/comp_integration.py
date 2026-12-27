"""comp-ai integration for OKTIMAS.

comp-ai (unverified) [1587] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trycompai/comp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMP_ENDPOINT = _val
        break
_COMP_AVAILABLE = bool(_COMP_ENDPOINT)
_COMP_IMPORT_ERROR = None if _COMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the comp-ai adapter"
)


_logger = logging.getLogger("oktimas.comp")


def is_comp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMP_AVAILABLE


def comp_memory_add(text: str, namespace: str = "comp") -> str:
    """Store a note in the OKTIMAS memory layer under the comp-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def comp_memory_search(query: str, namespace: str = "comp", k: int = 3) -> list:
    """Search OKTIMAS memory for comp-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def comp_get_info() -> dict:
    """Return comp-ai integration info for discovery/registry."""
    return {
        "name": "comp-ai",
        "repo": "https://github.com/trycompai/comp",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMP_AVAILABLE,
        "load_error": _COMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_comp_available",
            "comp_memory_add",
            "comp_memory_search",
        ],
    }


__all__ = [
    "is_comp_available",
    "comp_memory_add",
    "comp_memory_search",
    "comp_get_info",
]

if _COMP_AVAILABLE:
    _logger.info("comp-ai adapter configured")
else:
    _logger.debug("comp-ai adapter not configured")
