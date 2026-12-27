"""OpenCLI integration for OKTIMAS.

OpenCLI (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jackwener/opencli

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JACKWENER_OPENCLI_URL',)
_JACKWENER_OPENCLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JACKWENER_OPENCLI_ENDPOINT = _val
        break
_JACKWENER_OPENCLI_AVAILABLE = bool(_JACKWENER_OPENCLI_ENDPOINT)
_JACKWENER_OPENCLI_IMPORT_ERROR = None if _JACKWENER_OPENCLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCLI adapter"
)


_logger = logging.getLogger("oktimas.jackwener_opencli")


def is_jackwener_opencli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JACKWENER_OPENCLI_AVAILABLE


def jackwener_opencli_memory_add(text: str, namespace: str = "jackwener_opencli") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCLI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jackwener_opencli_memory_search(query: str, namespace: str = "jackwener_opencli", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCLI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jackwener_opencli_get_info() -> dict:
    """Return OpenCLI integration info for discovery/registry."""
    return {
        "name": "OpenCLI",
        "repo": "https://github.com/jackwener/opencli",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _JACKWENER_OPENCLI_AVAILABLE,
        "load_error": _JACKWENER_OPENCLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jackwener_opencli_available",
            "jackwener_opencli_memory_add",
            "jackwener_opencli_memory_search",
        ],
    }


__all__ = [
    "is_jackwener_opencli_available",
    "jackwener_opencli_memory_add",
    "jackwener_opencli_memory_search",
    "jackwener_opencli_get_info",
]

if _JACKWENER_OPENCLI_AVAILABLE:
    _logger.info("OpenCLI adapter configured")
else:
    _logger.debug("OpenCLI adapter not configured")
