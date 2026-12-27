"""OpenFn/adaptors integration for OKTIMAS.

OpenFn/adaptors (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenFn/adaptors

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENFN_ADAPTORS_URL',)
_OPENFN_ADAPTORS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENFN_ADAPTORS_ENDPOINT = _val
        break
_OPENFN_ADAPTORS_AVAILABLE = bool(_OPENFN_ADAPTORS_ENDPOINT)
_OPENFN_ADAPTORS_IMPORT_ERROR = None if _OPENFN_ADAPTORS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenFn/adaptors adapter"
)


_logger = logging.getLogger("oktimas.openfn_adaptors")


def is_openfn_adaptors_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENFN_ADAPTORS_AVAILABLE


def openfn_adaptors_memory_add(text: str, namespace: str = "openfn_adaptors") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenFn/adaptors namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openfn_adaptors_memory_search(query: str, namespace: str = "openfn_adaptors", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenFn/adaptors notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openfn_adaptors_get_info() -> dict:
    """Return OpenFn/adaptors integration info for discovery/registry."""
    return {
        "name": "OpenFn/adaptors",
        "repo": "https://github.com/OpenFn/adaptors",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENFN_ADAPTORS_AVAILABLE,
        "load_error": _OPENFN_ADAPTORS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openfn_adaptors_available",
            "openfn_adaptors_memory_add",
            "openfn_adaptors_memory_search",
        ],
    }


__all__ = [
    "is_openfn_adaptors_available",
    "openfn_adaptors_memory_add",
    "openfn_adaptors_memory_search",
    "openfn_adaptors_get_info",
]

if _OPENFN_ADAPTORS_AVAILABLE:
    _logger.info("OpenFn/adaptors adapter configured")
else:
    _logger.debug("OpenFn/adaptors adapter not configured")
