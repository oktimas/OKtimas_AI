"""OpenCPN/OpenCPN integration for OKTIMAS.

OpenCPN/OpenCPN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenCPN/OpenCPN

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCPN_OPENCPN_URL',)
_OPENCPN_OPENCPN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCPN_OPENCPN_ENDPOINT = _val
        break
_OPENCPN_OPENCPN_AVAILABLE = bool(_OPENCPN_OPENCPN_ENDPOINT)
_OPENCPN_OPENCPN_IMPORT_ERROR = None if _OPENCPN_OPENCPN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCPN/OpenCPN adapter"
)


_logger = logging.getLogger("oktimas.opencpn_opencpn")


def is_opencpn_opencpn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCPN_OPENCPN_AVAILABLE


def opencpn_opencpn_memory_add(text: str, namespace: str = "opencpn_opencpn") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCPN/OpenCPN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencpn_opencpn_memory_search(query: str, namespace: str = "opencpn_opencpn", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCPN/OpenCPN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencpn_opencpn_get_info() -> dict:
    """Return OpenCPN/OpenCPN integration info for discovery/registry."""
    return {
        "name": "OpenCPN/OpenCPN",
        "repo": "https://github.com/OpenCPN/OpenCPN",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCPN_OPENCPN_AVAILABLE,
        "load_error": _OPENCPN_OPENCPN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencpn_opencpn_available",
            "opencpn_opencpn_memory_add",
            "opencpn_opencpn_memory_search",
        ],
    }


__all__ = [
    "is_opencpn_opencpn_available",
    "opencpn_opencpn_memory_add",
    "opencpn_opencpn_memory_search",
    "opencpn_opencpn_get_info",
]

if _OPENCPN_OPENCPN_AVAILABLE:
    _logger.info("OpenCPN/OpenCPN adapter configured")
else:
    _logger.debug("OpenCPN/OpenCPN adapter not configured")
