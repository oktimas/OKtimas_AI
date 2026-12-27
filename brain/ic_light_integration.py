"""IC-Light integration for OKTIMAS.

IC-Light (unverified) [572] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lllyasviel/IC-Light

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IC_LIGHT_URL',)
_IC_LIGHT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IC_LIGHT_ENDPOINT = _val
        break
_IC_LIGHT_AVAILABLE = bool(_IC_LIGHT_ENDPOINT)
_IC_LIGHT_IMPORT_ERROR = None if _IC_LIGHT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the IC-Light adapter"
)


_logger = logging.getLogger("oktimas.ic_light")


def is_ic_light_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IC_LIGHT_AVAILABLE


def ic_light_memory_add(text: str, namespace: str = "ic_light") -> str:
    """Store a note in the OKTIMAS memory layer under the IC-Light namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ic_light_memory_search(query: str, namespace: str = "ic_light", k: int = 3) -> list:
    """Search OKTIMAS memory for IC-Light notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ic_light_get_info() -> dict:
    """Return IC-Light integration info for discovery/registry."""
    return {
        "name": "IC-Light",
        "repo": "https://github.com/lllyasviel/IC-Light",
        "license": "unverified",
        "kind": "adapter",
        "available": _IC_LIGHT_AVAILABLE,
        "load_error": _IC_LIGHT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ic_light_available",
            "ic_light_memory_add",
            "ic_light_memory_search",
        ],
    }


__all__ = [
    "is_ic_light_available",
    "ic_light_memory_add",
    "ic_light_memory_search",
    "ic_light_get_info",
]

if _IC_LIGHT_AVAILABLE:
    _logger.info("IC-Light adapter configured")
else:
    _logger.debug("IC-Light adapter not configured")
