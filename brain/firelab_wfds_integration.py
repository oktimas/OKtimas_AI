"""firelab/wfds integration for OKTIMAS.

firelab/wfds (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firelab/wfds

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIRELAB_WFDS_URL',)
_FIRELAB_WFDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIRELAB_WFDS_ENDPOINT = _val
        break
_FIRELAB_WFDS_AVAILABLE = bool(_FIRELAB_WFDS_ENDPOINT)
_FIRELAB_WFDS_IMPORT_ERROR = None if _FIRELAB_WFDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firelab/wfds adapter"
)


_logger = logging.getLogger("oktimas.firelab_wfds")


def is_firelab_wfds_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIRELAB_WFDS_AVAILABLE


def firelab_wfds_memory_add(text: str, namespace: str = "firelab_wfds") -> str:
    """Store a note in the OKTIMAS memory layer under the firelab/wfds namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firelab_wfds_memory_search(query: str, namespace: str = "firelab_wfds", k: int = 3) -> list:
    """Search OKTIMAS memory for firelab/wfds notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firelab_wfds_get_info() -> dict:
    """Return firelab/wfds integration info for discovery/registry."""
    return {
        "name": "firelab/wfds",
        "repo": "https://github.com/firelab/wfds",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIRELAB_WFDS_AVAILABLE,
        "load_error": _FIRELAB_WFDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firelab_wfds_available",
            "firelab_wfds_memory_add",
            "firelab_wfds_memory_search",
        ],
    }


__all__ = [
    "is_firelab_wfds_available",
    "firelab_wfds_memory_add",
    "firelab_wfds_memory_search",
    "firelab_wfds_get_info",
]

if _FIRELAB_WFDS_AVAILABLE:
    _logger.info("firelab/wfds adapter configured")
else:
    _logger.debug("firelab/wfds adapter not configured")
