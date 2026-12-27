"""FDio/vpp integration for OKTIMAS.

FDio/vpp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FDio/vpp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FDIO_VPP_URL',)
_FDIO_VPP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FDIO_VPP_ENDPOINT = _val
        break
_FDIO_VPP_AVAILABLE = bool(_FDIO_VPP_ENDPOINT)
_FDIO_VPP_IMPORT_ERROR = None if _FDIO_VPP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FDio/vpp adapter"
)


_logger = logging.getLogger("oktimas.fdio_vpp")


def is_fdio_vpp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FDIO_VPP_AVAILABLE


def fdio_vpp_memory_add(text: str, namespace: str = "fdio_vpp") -> str:
    """Store a note in the OKTIMAS memory layer under the FDio/vpp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fdio_vpp_memory_search(query: str, namespace: str = "fdio_vpp", k: int = 3) -> list:
    """Search OKTIMAS memory for FDio/vpp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fdio_vpp_get_info() -> dict:
    """Return FDio/vpp integration info for discovery/registry."""
    return {
        "name": "FDio/vpp",
        "repo": "https://github.com/FDio/vpp",
        "license": "unverified",
        "kind": "adapter",
        "available": _FDIO_VPP_AVAILABLE,
        "load_error": _FDIO_VPP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fdio_vpp_available",
            "fdio_vpp_memory_add",
            "fdio_vpp_memory_search",
        ],
    }


__all__ = [
    "is_fdio_vpp_available",
    "fdio_vpp_memory_add",
    "fdio_vpp_memory_search",
    "fdio_vpp_get_info",
]

if _FDIO_VPP_AVAILABLE:
    _logger.info("FDio/vpp adapter configured")
else:
    _logger.debug("FDio/vpp adapter not configured")
