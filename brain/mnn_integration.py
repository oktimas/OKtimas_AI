"""MNN integration for OKTIMAS.

MNN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba/MNN

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MNN_URL',)
_MNN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MNN_ENDPOINT = _val
        break
_MNN_AVAILABLE = bool(_MNN_ENDPOINT)
_MNN_IMPORT_ERROR = None if _MNN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MNN adapter"
)


_logger = logging.getLogger("oktimas.mnn")


def is_mnn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MNN_AVAILABLE


def mnn_memory_add(text: str, namespace: str = "mnn") -> str:
    """Store a note in the OKTIMAS memory layer under the MNN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mnn_memory_search(query: str, namespace: str = "mnn", k: int = 3) -> list:
    """Search OKTIMAS memory for MNN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mnn_get_info() -> dict:
    """Return MNN integration info for discovery/registry."""
    return {
        "name": "MNN",
        "repo": "https://github.com/alibaba/MNN",
        "license": "unverified",
        "kind": "adapter",
        "available": _MNN_AVAILABLE,
        "load_error": _MNN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mnn_available",
            "mnn_memory_add",
            "mnn_memory_search",
        ],
    }


__all__ = [
    "is_mnn_available",
    "mnn_memory_add",
    "mnn_memory_search",
    "mnn_get_info",
]

if _MNN_AVAILABLE:
    _logger.info("MNN adapter configured")
else:
    _logger.debug("MNN adapter not configured")
