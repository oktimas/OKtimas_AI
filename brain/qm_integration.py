"""qm integration for OKTIMAS.

qm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yc-software/qm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QM_URL',)
_QM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QM_ENDPOINT = _val
        break
_QM_AVAILABLE = bool(_QM_ENDPOINT)
_QM_IMPORT_ERROR = None if _QM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the qm adapter"
)


_logger = logging.getLogger("oktimas.qm")


def is_qm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QM_AVAILABLE


def qm_memory_add(text: str, namespace: str = "qm") -> str:
    """Store a note in the OKTIMAS memory layer under the qm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qm_memory_search(query: str, namespace: str = "qm", k: int = 3) -> list:
    """Search OKTIMAS memory for qm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qm_get_info() -> dict:
    """Return qm integration info for discovery/registry."""
    return {
        "name": "qm",
        "repo": "https://github.com/yc-software/qm",
        "license": "unverified",
        "kind": "adapter",
        "available": _QM_AVAILABLE,
        "load_error": _QM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qm_available",
            "qm_memory_add",
            "qm_memory_search",
        ],
    }


__all__ = [
    "is_qm_available",
    "qm_memory_add",
    "qm_memory_search",
    "qm_get_info",
]

if _QM_AVAILABLE:
    _logger.info("qm adapter configured")
else:
    _logger.debug("qm adapter not configured")
