"""EasyR1 integration for OKTIMAS.

EasyR1 (unverified) [108] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hiyouga/EasyR1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EASYR1_URL',)
_EASYR1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EASYR1_ENDPOINT = _val
        break
_EASYR1_AVAILABLE = bool(_EASYR1_ENDPOINT)
_EASYR1_IMPORT_ERROR = None if _EASYR1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EasyR1 adapter"
)


_logger = logging.getLogger("oktimas.easyr1")


def is_easyr1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EASYR1_AVAILABLE


def easyr1_memory_add(text: str, namespace: str = "easyr1") -> str:
    """Store a note in the OKTIMAS memory layer under the EasyR1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easyr1_memory_search(query: str, namespace: str = "easyr1", k: int = 3) -> list:
    """Search OKTIMAS memory for EasyR1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easyr1_get_info() -> dict:
    """Return EasyR1 integration info for discovery/registry."""
    return {
        "name": "EasyR1",
        "repo": "https://github.com/hiyouga/EasyR1",
        "license": "unverified",
        "kind": "adapter",
        "available": _EASYR1_AVAILABLE,
        "load_error": _EASYR1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_easyr1_available",
            "easyr1_memory_add",
            "easyr1_memory_search",
        ],
    }


__all__ = [
    "is_easyr1_available",
    "easyr1_memory_add",
    "easyr1_memory_search",
    "easyr1_get_info",
]

if _EASYR1_AVAILABLE:
    _logger.info("EasyR1 adapter configured")
else:
    _logger.debug("EasyR1 adapter not configured")
