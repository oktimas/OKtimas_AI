"""kinverarity1/lasio integration for OKTIMAS.

kinverarity1/lasio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kinverarity1/lasio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KINVERARITY1_LASIO_URL',)
_KINVERARITY1_LASIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KINVERARITY1_LASIO_ENDPOINT = _val
        break
_KINVERARITY1_LASIO_AVAILABLE = bool(_KINVERARITY1_LASIO_ENDPOINT)
_KINVERARITY1_LASIO_IMPORT_ERROR = None if _KINVERARITY1_LASIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kinverarity1/lasio adapter"
)


_logger = logging.getLogger("oktimas.kinverarity1_lasio")


def is_kinverarity1_lasio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KINVERARITY1_LASIO_AVAILABLE


def kinverarity1_lasio_memory_add(text: str, namespace: str = "kinverarity1_lasio") -> str:
    """Store a note in the OKTIMAS memory layer under the kinverarity1/lasio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kinverarity1_lasio_memory_search(query: str, namespace: str = "kinverarity1_lasio", k: int = 3) -> list:
    """Search OKTIMAS memory for kinverarity1/lasio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kinverarity1_lasio_get_info() -> dict:
    """Return kinverarity1/lasio integration info for discovery/registry."""
    return {
        "name": "kinverarity1/lasio",
        "repo": "https://github.com/kinverarity1/lasio",
        "license": "unverified",
        "kind": "adapter",
        "available": _KINVERARITY1_LASIO_AVAILABLE,
        "load_error": _KINVERARITY1_LASIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kinverarity1_lasio_available",
            "kinverarity1_lasio_memory_add",
            "kinverarity1_lasio_memory_search",
        ],
    }


__all__ = [
    "is_kinverarity1_lasio_available",
    "kinverarity1_lasio_memory_add",
    "kinverarity1_lasio_memory_search",
    "kinverarity1_lasio_get_info",
]

if _KINVERARITY1_LASIO_AVAILABLE:
    _logger.info("kinverarity1/lasio adapter configured")
else:
    _logger.debug("kinverarity1/lasio adapter not configured")
