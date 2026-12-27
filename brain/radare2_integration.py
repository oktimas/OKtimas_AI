"""radare2 integration for OKTIMAS.

radare2 (unverified) [445] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/radareorg/radare2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RADARE2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RADARE2_ENDPOINT = _val
        break
_RADARE2_AVAILABLE = bool(_RADARE2_ENDPOINT)
_RADARE2_IMPORT_ERROR = None if _RADARE2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the radare2 adapter"
)


_logger = logging.getLogger("oktimas.radare2")


def is_radare2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RADARE2_AVAILABLE


def radare2_memory_add(text: str, namespace: str = "radare2") -> str:
    """Store a note in the OKTIMAS memory layer under the radare2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def radare2_memory_search(query: str, namespace: str = "radare2", k: int = 3) -> list:
    """Search OKTIMAS memory for radare2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def radare2_get_info() -> dict:
    """Return radare2 integration info for discovery/registry."""
    return {
        "name": "radare2",
        "repo": "https://github.com/radareorg/radare2",
        "license": "unverified",
        "kind": "adapter",
        "available": _RADARE2_AVAILABLE,
        "load_error": _RADARE2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_radare2_available",
            "radare2_memory_add",
            "radare2_memory_search",
        ],
    }


__all__ = [
    "is_radare2_available",
    "radare2_memory_add",
    "radare2_memory_search",
    "radare2_get_info",
]

if _RADARE2_AVAILABLE:
    _logger.info("radare2 adapter configured")
else:
    _logger.debug("radare2 adapter not configured")
