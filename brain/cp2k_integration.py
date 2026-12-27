"""CP2K integration for OKTIMAS.

CP2K (unverified) [987] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cp2k/cp2k

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CP2K_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CP2K_ENDPOINT = _val
        break
_CP2K_AVAILABLE = bool(_CP2K_ENDPOINT)
_CP2K_IMPORT_ERROR = None if _CP2K_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CP2K adapter"
)


_logger = logging.getLogger("oktimas.cp2k")


def is_cp2k_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CP2K_AVAILABLE


def cp2k_memory_add(text: str, namespace: str = "cp2k") -> str:
    """Store a note in the OKTIMAS memory layer under the CP2K namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cp2k_memory_search(query: str, namespace: str = "cp2k", k: int = 3) -> list:
    """Search OKTIMAS memory for CP2K notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cp2k_get_info() -> dict:
    """Return CP2K integration info for discovery/registry."""
    return {
        "name": "CP2K",
        "repo": "https://github.com/cp2k/cp2k",
        "license": "unverified",
        "kind": "adapter",
        "available": _CP2K_AVAILABLE,
        "load_error": _CP2K_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cp2k_available",
            "cp2k_memory_add",
            "cp2k_memory_search",
        ],
    }


__all__ = [
    "is_cp2k_available",
    "cp2k_memory_add",
    "cp2k_memory_search",
    "cp2k_get_info",
]

if _CP2K_AVAILABLE:
    _logger.info("CP2K adapter configured")
else:
    _logger.debug("CP2K adapter not configured")
