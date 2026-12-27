"""bdring/FluidNC integration for OKTIMAS.

bdring/FluidNC (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bdring/FluidNC

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BDRING_FLUIDNC_URL',)
_BDRING_FLUIDNC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BDRING_FLUIDNC_ENDPOINT = _val
        break
_BDRING_FLUIDNC_AVAILABLE = bool(_BDRING_FLUIDNC_ENDPOINT)
_BDRING_FLUIDNC_IMPORT_ERROR = None if _BDRING_FLUIDNC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bdring/FluidNC adapter"
)


_logger = logging.getLogger("oktimas.bdring_fluidnc")


def is_bdring_fluidnc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BDRING_FLUIDNC_AVAILABLE


def bdring_fluidnc_memory_add(text: str, namespace: str = "bdring_fluidnc") -> str:
    """Store a note in the OKTIMAS memory layer under the bdring/FluidNC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bdring_fluidnc_memory_search(query: str, namespace: str = "bdring_fluidnc", k: int = 3) -> list:
    """Search OKTIMAS memory for bdring/FluidNC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bdring_fluidnc_get_info() -> dict:
    """Return bdring/FluidNC integration info for discovery/registry."""
    return {
        "name": "bdring/FluidNC",
        "repo": "https://github.com/bdring/FluidNC",
        "license": "unverified",
        "kind": "adapter",
        "available": _BDRING_FLUIDNC_AVAILABLE,
        "load_error": _BDRING_FLUIDNC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bdring_fluidnc_available",
            "bdring_fluidnc_memory_add",
            "bdring_fluidnc_memory_search",
        ],
    }


__all__ = [
    "is_bdring_fluidnc_available",
    "bdring_fluidnc_memory_add",
    "bdring_fluidnc_memory_search",
    "bdring_fluidnc_get_info",
]

if _BDRING_FLUIDNC_AVAILABLE:
    _logger.info("bdring/FluidNC adapter configured")
else:
    _logger.debug("bdring/FluidNC adapter not configured")
