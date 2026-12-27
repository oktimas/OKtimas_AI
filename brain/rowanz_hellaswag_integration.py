"""rowanz/hellaswag integration for OKTIMAS.

rowanz/hellaswag (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rowanz/hellaswag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROWANZ_HELLASWAG_URL',)
_ROWANZ_HELLASWAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROWANZ_HELLASWAG_ENDPOINT = _val
        break
_ROWANZ_HELLASWAG_AVAILABLE = bool(_ROWANZ_HELLASWAG_ENDPOINT)
_ROWANZ_HELLASWAG_IMPORT_ERROR = None if _ROWANZ_HELLASWAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rowanz/hellaswag adapter"
)


_logger = logging.getLogger("oktimas.rowanz_hellaswag")


def is_rowanz_hellaswag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROWANZ_HELLASWAG_AVAILABLE


def rowanz_hellaswag_memory_add(text: str, namespace: str = "rowanz_hellaswag") -> str:
    """Store a note in the OKTIMAS memory layer under the rowanz/hellaswag namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rowanz_hellaswag_memory_search(query: str, namespace: str = "rowanz_hellaswag", k: int = 3) -> list:
    """Search OKTIMAS memory for rowanz/hellaswag notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rowanz_hellaswag_get_info() -> dict:
    """Return rowanz/hellaswag integration info for discovery/registry."""
    return {
        "name": "rowanz/hellaswag",
        "repo": "https://github.com/rowanz/hellaswag",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROWANZ_HELLASWAG_AVAILABLE,
        "load_error": _ROWANZ_HELLASWAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rowanz_hellaswag_available",
            "rowanz_hellaswag_memory_add",
            "rowanz_hellaswag_memory_search",
        ],
    }


__all__ = [
    "is_rowanz_hellaswag_available",
    "rowanz_hellaswag_memory_add",
    "rowanz_hellaswag_memory_search",
    "rowanz_hellaswag_get_info",
]

if _ROWANZ_HELLASWAG_AVAILABLE:
    _logger.info("rowanz/hellaswag adapter configured")
else:
    _logger.debug("rowanz/hellaswag adapter not configured")
