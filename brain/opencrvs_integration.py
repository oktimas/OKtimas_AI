"""OpenCRVS integration for OKTIMAS.

OpenCRVS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opencrvs/opencrvs-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCRVS_URL',)
_OPENCRVS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCRVS_ENDPOINT = _val
        break
_OPENCRVS_AVAILABLE = bool(_OPENCRVS_ENDPOINT)
_OPENCRVS_IMPORT_ERROR = None if _OPENCRVS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCRVS adapter"
)


_logger = logging.getLogger("oktimas.opencrvs")


def is_opencrvs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCRVS_AVAILABLE


def opencrvs_memory_add(text: str, namespace: str = "opencrvs") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCRVS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencrvs_memory_search(query: str, namespace: str = "opencrvs", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCRVS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencrvs_get_info() -> dict:
    """Return OpenCRVS integration info for discovery/registry."""
    return {
        "name": "OpenCRVS",
        "repo": "https://github.com/opencrvs/opencrvs-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCRVS_AVAILABLE,
        "load_error": _OPENCRVS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencrvs_available",
            "opencrvs_memory_add",
            "opencrvs_memory_search",
        ],
    }


__all__ = [
    "is_opencrvs_available",
    "opencrvs_memory_add",
    "opencrvs_memory_search",
    "opencrvs_get_info",
]

if _OPENCRVS_AVAILABLE:
    _logger.info("OpenCRVS adapter configured")
else:
    _logger.debug("OpenCRVS adapter not configured")
