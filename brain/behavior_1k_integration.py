"""BEHAVIOR-1K integration for OKTIMAS.

BEHAVIOR-1K (unverified) [532] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/StanfordVL/BEHAVIOR-1K

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BEHAVIOR_1K_URL',)
_BEHAVIOR_1K_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BEHAVIOR_1K_ENDPOINT = _val
        break
_BEHAVIOR_1K_AVAILABLE = bool(_BEHAVIOR_1K_ENDPOINT)
_BEHAVIOR_1K_IMPORT_ERROR = None if _BEHAVIOR_1K_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BEHAVIOR-1K adapter"
)


_logger = logging.getLogger("oktimas.behavior_1k")


def is_behavior_1k_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BEHAVIOR_1K_AVAILABLE


def behavior_1k_memory_add(text: str, namespace: str = "behavior_1k") -> str:
    """Store a note in the OKTIMAS memory layer under the BEHAVIOR-1K namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def behavior_1k_memory_search(query: str, namespace: str = "behavior_1k", k: int = 3) -> list:
    """Search OKTIMAS memory for BEHAVIOR-1K notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def behavior_1k_get_info() -> dict:
    """Return BEHAVIOR-1K integration info for discovery/registry."""
    return {
        "name": "BEHAVIOR-1K",
        "repo": "https://github.com/StanfordVL/BEHAVIOR-1K",
        "license": "unverified",
        "kind": "adapter",
        "available": _BEHAVIOR_1K_AVAILABLE,
        "load_error": _BEHAVIOR_1K_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_behavior_1k_available",
            "behavior_1k_memory_add",
            "behavior_1k_memory_search",
        ],
    }


__all__ = [
    "is_behavior_1k_available",
    "behavior_1k_memory_add",
    "behavior_1k_memory_search",
    "behavior_1k_get_info",
]

if _BEHAVIOR_1K_AVAILABLE:
    _logger.info("BEHAVIOR-1K adapter configured")
else:
    _logger.debug("BEHAVIOR-1K adapter not configured")
