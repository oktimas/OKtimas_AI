"""firemodels/fds integration for OKTIMAS.

firemodels/fds (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firemodels/fds

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIREMODELS_FDS_URL',)
_FIREMODELS_FDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIREMODELS_FDS_ENDPOINT = _val
        break
_FIREMODELS_FDS_AVAILABLE = bool(_FIREMODELS_FDS_ENDPOINT)
_FIREMODELS_FDS_IMPORT_ERROR = None if _FIREMODELS_FDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firemodels/fds adapter"
)


_logger = logging.getLogger("oktimas.firemodels_fds")


def is_firemodels_fds_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIREMODELS_FDS_AVAILABLE


def firemodels_fds_memory_add(text: str, namespace: str = "firemodels_fds") -> str:
    """Store a note in the OKTIMAS memory layer under the firemodels/fds namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firemodels_fds_memory_search(query: str, namespace: str = "firemodels_fds", k: int = 3) -> list:
    """Search OKTIMAS memory for firemodels/fds notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firemodels_fds_get_info() -> dict:
    """Return firemodels/fds integration info for discovery/registry."""
    return {
        "name": "firemodels/fds",
        "repo": "https://github.com/firemodels/fds",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIREMODELS_FDS_AVAILABLE,
        "load_error": _FIREMODELS_FDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firemodels_fds_available",
            "firemodels_fds_memory_add",
            "firemodels_fds_memory_search",
        ],
    }


__all__ = [
    "is_firemodels_fds_available",
    "firemodels_fds_memory_add",
    "firemodels_fds_memory_search",
    "firemodels_fds_get_info",
]

if _FIREMODELS_FDS_AVAILABLE:
    _logger.info("firemodels/fds adapter configured")
else:
    _logger.debug("firemodels/fds adapter not configured")
