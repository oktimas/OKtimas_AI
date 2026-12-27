"""cactus integration for OKTIMAS.

cactus (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cactus-compute/cactus

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CACTUS_COMPUTE_CACTUS_URL',)
_CACTUS_COMPUTE_CACTUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CACTUS_COMPUTE_CACTUS_ENDPOINT = _val
        break
_CACTUS_COMPUTE_CACTUS_AVAILABLE = bool(_CACTUS_COMPUTE_CACTUS_ENDPOINT)
_CACTUS_COMPUTE_CACTUS_IMPORT_ERROR = None if _CACTUS_COMPUTE_CACTUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cactus adapter"
)


_logger = logging.getLogger("oktimas.cactus_compute_cactus")


def is_cactus_compute_cactus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CACTUS_COMPUTE_CACTUS_AVAILABLE


def cactus_compute_cactus_memory_add(text: str, namespace: str = "cactus_compute_cactus") -> str:
    """Store a note in the OKTIMAS memory layer under the cactus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cactus_compute_cactus_memory_search(query: str, namespace: str = "cactus_compute_cactus", k: int = 3) -> list:
    """Search OKTIMAS memory for cactus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cactus_compute_cactus_get_info() -> dict:
    """Return cactus integration info for discovery/registry."""
    return {
        "name": "cactus",
        "repo": "https://github.com/cactus-compute/cactus",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CACTUS_COMPUTE_CACTUS_AVAILABLE,
        "load_error": _CACTUS_COMPUTE_CACTUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cactus_compute_cactus_available",
            "cactus_compute_cactus_memory_add",
            "cactus_compute_cactus_memory_search",
        ],
    }


__all__ = [
    "is_cactus_compute_cactus_available",
    "cactus_compute_cactus_memory_add",
    "cactus_compute_cactus_memory_search",
    "cactus_compute_cactus_get_info",
]

if _CACTUS_COMPUTE_CACTUS_AVAILABLE:
    _logger.info("cactus adapter configured")
else:
    _logger.debug("cactus adapter not configured")
