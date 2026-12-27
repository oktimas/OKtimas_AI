"""OpenFn/lightning integration for OKTIMAS.

OpenFn/lightning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenFn/lightning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENFN_LIGHTNING_URL',)
_OPENFN_LIGHTNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENFN_LIGHTNING_ENDPOINT = _val
        break
_OPENFN_LIGHTNING_AVAILABLE = bool(_OPENFN_LIGHTNING_ENDPOINT)
_OPENFN_LIGHTNING_IMPORT_ERROR = None if _OPENFN_LIGHTNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenFn/lightning adapter"
)


_logger = logging.getLogger("oktimas.openfn_lightning")


def is_openfn_lightning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENFN_LIGHTNING_AVAILABLE


def openfn_lightning_memory_add(text: str, namespace: str = "openfn_lightning") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenFn/lightning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openfn_lightning_memory_search(query: str, namespace: str = "openfn_lightning", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenFn/lightning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openfn_lightning_get_info() -> dict:
    """Return OpenFn/lightning integration info for discovery/registry."""
    return {
        "name": "OpenFn/lightning",
        "repo": "https://github.com/OpenFn/lightning",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENFN_LIGHTNING_AVAILABLE,
        "load_error": _OPENFN_LIGHTNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openfn_lightning_available",
            "openfn_lightning_memory_add",
            "openfn_lightning_memory_search",
        ],
    }


__all__ = [
    "is_openfn_lightning_available",
    "openfn_lightning_memory_add",
    "openfn_lightning_memory_search",
    "openfn_lightning_get_info",
]

if _OPENFN_LIGHTNING_AVAILABLE:
    _logger.info("OpenFn/lightning adapter configured")
else:
    _logger.debug("OpenFn/lightning adapter not configured")
