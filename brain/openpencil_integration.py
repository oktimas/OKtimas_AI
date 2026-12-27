"""openpencil integration for OKTIMAS.

openpencil (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zseven-w/openpencil

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENPENCIL_URL',)
_OPENPENCIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPENCIL_ENDPOINT = _val
        break
_OPENPENCIL_AVAILABLE = bool(_OPENPENCIL_ENDPOINT)
_OPENPENCIL_IMPORT_ERROR = None if _OPENPENCIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openpencil adapter"
)


_logger = logging.getLogger("oktimas.openpencil")


def is_openpencil_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPENCIL_AVAILABLE


def openpencil_memory_add(text: str, namespace: str = "openpencil") -> str:
    """Store a note in the OKTIMAS memory layer under the openpencil namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openpencil_memory_search(query: str, namespace: str = "openpencil", k: int = 3) -> list:
    """Search OKTIMAS memory for openpencil notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openpencil_get_info() -> dict:
    """Return openpencil integration info for discovery/registry."""
    return {
        "name": "openpencil",
        "repo": "https://github.com/zseven-w/openpencil",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENPENCIL_AVAILABLE,
        "load_error": _OPENPENCIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openpencil_available",
            "openpencil_memory_add",
            "openpencil_memory_search",
        ],
    }


__all__ = [
    "is_openpencil_available",
    "openpencil_memory_add",
    "openpencil_memory_search",
    "openpencil_get_info",
]

if _OPENPENCIL_AVAILABLE:
    _logger.info("openpencil adapter configured")
else:
    _logger.debug("openpencil adapter not configured")
