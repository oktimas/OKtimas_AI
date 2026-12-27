"""openpi integration for OKTIMAS.

Robot policy models (GPU).
https://github.com/Physical-Intelligence/openpi

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENPI_DIR',)
_OPENPI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPI_ENDPOINT = _val
        break
_OPENPI_AVAILABLE = bool(_OPENPI_ENDPOINT)
_OPENPI_IMPORT_ERROR = None if _OPENPI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openpi adapter"
)


_logger = logging.getLogger("oktimas.openpi")


def is_openpi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPI_AVAILABLE


def openpi_memory_add(text: str, namespace: str = "openpi") -> str:
    """Store a note in the OKTIMAS memory layer under the openpi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openpi_memory_search(query: str, namespace: str = "openpi", k: int = 3) -> list:
    """Search OKTIMAS memory for openpi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openpi_get_info() -> dict:
    """Return openpi integration info for discovery/registry."""
    return {
        "name": "openpi",
        "repo": "https://github.com/Physical-Intelligence/openpi",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENPI_AVAILABLE,
        "load_error": _OPENPI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openpi_available",
            "openpi_memory_add",
            "openpi_memory_search",
        ],
    }


__all__ = [
    "is_openpi_available",
    "openpi_memory_add",
    "openpi_memory_search",
    "openpi_get_info",
]

if _OPENPI_AVAILABLE:
    _logger.info("openpi adapter configured")
else:
    _logger.debug("openpi adapter not configured")
