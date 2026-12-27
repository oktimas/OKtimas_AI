"""equinor/segyio integration for OKTIMAS.

equinor/segyio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/equinor/segyio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EQUINOR_SEGYIO_URL',)
_EQUINOR_SEGYIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EQUINOR_SEGYIO_ENDPOINT = _val
        break
_EQUINOR_SEGYIO_AVAILABLE = bool(_EQUINOR_SEGYIO_ENDPOINT)
_EQUINOR_SEGYIO_IMPORT_ERROR = None if _EQUINOR_SEGYIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the equinor/segyio adapter"
)


_logger = logging.getLogger("oktimas.equinor_segyio")


def is_equinor_segyio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EQUINOR_SEGYIO_AVAILABLE


def equinor_segyio_memory_add(text: str, namespace: str = "equinor_segyio") -> str:
    """Store a note in the OKTIMAS memory layer under the equinor/segyio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def equinor_segyio_memory_search(query: str, namespace: str = "equinor_segyio", k: int = 3) -> list:
    """Search OKTIMAS memory for equinor/segyio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def equinor_segyio_get_info() -> dict:
    """Return equinor/segyio integration info for discovery/registry."""
    return {
        "name": "equinor/segyio",
        "repo": "https://github.com/equinor/segyio",
        "license": "unverified",
        "kind": "adapter",
        "available": _EQUINOR_SEGYIO_AVAILABLE,
        "load_error": _EQUINOR_SEGYIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_equinor_segyio_available",
            "equinor_segyio_memory_add",
            "equinor_segyio_memory_search",
        ],
    }


__all__ = [
    "is_equinor_segyio_available",
    "equinor_segyio_memory_add",
    "equinor_segyio_memory_search",
    "equinor_segyio_get_info",
]

if _EQUINOR_SEGYIO_AVAILABLE:
    _logger.info("equinor/segyio adapter configured")
else:
    _logger.debug("equinor/segyio adapter not configured")
