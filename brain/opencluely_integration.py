"""OpenCluely integration for OKTIMAS.

OpenCluely (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TechyCSR/OpenCluely

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCLUELY_URL',)
_OPENCLUELY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCLUELY_ENDPOINT = _val
        break
_OPENCLUELY_AVAILABLE = bool(_OPENCLUELY_ENDPOINT)
_OPENCLUELY_IMPORT_ERROR = None if _OPENCLUELY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCluely adapter"
)


_logger = logging.getLogger("oktimas.opencluely")


def is_opencluely_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCLUELY_AVAILABLE


def opencluely_memory_add(text: str, namespace: str = "opencluely") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCluely namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencluely_memory_search(query: str, namespace: str = "opencluely", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCluely notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencluely_get_info() -> dict:
    """Return OpenCluely integration info for discovery/registry."""
    return {
        "name": "OpenCluely",
        "repo": "https://github.com/TechyCSR/OpenCluely",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCLUELY_AVAILABLE,
        "load_error": _OPENCLUELY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencluely_available",
            "opencluely_memory_add",
            "opencluely_memory_search",
        ],
    }


__all__ = [
    "is_opencluely_available",
    "opencluely_memory_add",
    "opencluely_memory_search",
    "opencluely_get_info",
]

if _OPENCLUELY_AVAILABLE:
    _logger.info("OpenCluely adapter configured")
else:
    _logger.debug("OpenCluely adapter not configured")
