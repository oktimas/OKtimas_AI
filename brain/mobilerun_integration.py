"""mobilerun integration for OKTIMAS.

mobilerun (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/droidrun/mobilerun

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOBILERUN_URL',)
_MOBILERUN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOBILERUN_ENDPOINT = _val
        break
_MOBILERUN_AVAILABLE = bool(_MOBILERUN_ENDPOINT)
_MOBILERUN_IMPORT_ERROR = None if _MOBILERUN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mobilerun adapter"
)


_logger = logging.getLogger("oktimas.mobilerun")


def is_mobilerun_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOBILERUN_AVAILABLE


def mobilerun_memory_add(text: str, namespace: str = "mobilerun") -> str:
    """Store a note in the OKTIMAS memory layer under the mobilerun namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mobilerun_memory_search(query: str, namespace: str = "mobilerun", k: int = 3) -> list:
    """Search OKTIMAS memory for mobilerun notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mobilerun_get_info() -> dict:
    """Return mobilerun integration info for discovery/registry."""
    return {
        "name": "mobilerun",
        "repo": "https://github.com/droidrun/mobilerun",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOBILERUN_AVAILABLE,
        "load_error": _MOBILERUN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mobilerun_available",
            "mobilerun_memory_add",
            "mobilerun_memory_search",
        ],
    }


__all__ = [
    "is_mobilerun_available",
    "mobilerun_memory_add",
    "mobilerun_memory_search",
    "mobilerun_get_info",
]

if _MOBILERUN_AVAILABLE:
    _logger.info("mobilerun adapter configured")
else:
    _logger.debug("mobilerun adapter not configured")
