"""OpenCLI integration for OKTIMAS.

OpenCLI (Apache-2.0) [9] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jackwener/OpenCLI

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCLI_URL',)
_OPENCLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCLI_ENDPOINT = _val
        break
_OPENCLI_AVAILABLE = bool(_OPENCLI_ENDPOINT)
_OPENCLI_IMPORT_ERROR = None if _OPENCLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCLI adapter"
)


_logger = logging.getLogger("oktimas.opencli")


def is_opencli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCLI_AVAILABLE


def opencli_memory_add(text: str, namespace: str = "opencli") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCLI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencli_memory_search(query: str, namespace: str = "opencli", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCLI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencli_get_info() -> dict:
    """Return OpenCLI integration info for discovery/registry."""
    return {
        "name": "OpenCLI",
        "repo": "https://github.com/jackwener/OpenCLI",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENCLI_AVAILABLE,
        "load_error": _OPENCLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencli_available",
            "opencli_memory_add",
            "opencli_memory_search",
        ],
    }


__all__ = [
    "is_opencli_available",
    "opencli_memory_add",
    "opencli_memory_search",
    "opencli_get_info",
]

if _OPENCLI_AVAILABLE:
    _logger.info("OpenCLI adapter configured")
else:
    _logger.debug("OpenCLI adapter not configured")
