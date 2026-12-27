"""goose integration for OKTIMAS.

goose (Apache-2.0) [1] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aaif-goose/goose

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOSE_I2_URL',)
_GOOSE_I2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOSE_I2_ENDPOINT = _val
        break
_GOOSE_I2_AVAILABLE = bool(_GOOSE_I2_ENDPOINT)
_GOOSE_I2_IMPORT_ERROR = None if _GOOSE_I2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the goose adapter"
)


_logger = logging.getLogger("oktimas.goose_i2")


def is_goose_i2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOSE_I2_AVAILABLE


def goose_i2_memory_add(text: str, namespace: str = "goose_i2") -> str:
    """Store a note in the OKTIMAS memory layer under the goose namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def goose_i2_memory_search(query: str, namespace: str = "goose_i2", k: int = 3) -> list:
    """Search OKTIMAS memory for goose notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def goose_i2_get_info() -> dict:
    """Return goose integration info for discovery/registry."""
    return {
        "name": "goose",
        "repo": "https://github.com/aaif-goose/goose",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GOOSE_I2_AVAILABLE,
        "load_error": _GOOSE_I2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_goose_i2_available",
            "goose_i2_memory_add",
            "goose_i2_memory_search",
        ],
    }


__all__ = [
    "is_goose_i2_available",
    "goose_i2_memory_add",
    "goose_i2_memory_search",
    "goose_i2_get_info",
]

if _GOOSE_I2_AVAILABLE:
    _logger.info("goose adapter configured")
else:
    _logger.debug("goose adapter not configured")
