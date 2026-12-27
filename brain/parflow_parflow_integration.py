"""parflow/parflow integration for OKTIMAS.

parflow/parflow (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/parflow/parflow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PARFLOW_PARFLOW_URL',)
_PARFLOW_PARFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PARFLOW_PARFLOW_ENDPOINT = _val
        break
_PARFLOW_PARFLOW_AVAILABLE = bool(_PARFLOW_PARFLOW_ENDPOINT)
_PARFLOW_PARFLOW_IMPORT_ERROR = None if _PARFLOW_PARFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the parflow/parflow adapter"
)


_logger = logging.getLogger("oktimas.parflow_parflow")


def is_parflow_parflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PARFLOW_PARFLOW_AVAILABLE


def parflow_parflow_memory_add(text: str, namespace: str = "parflow_parflow") -> str:
    """Store a note in the OKTIMAS memory layer under the parflow/parflow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def parflow_parflow_memory_search(query: str, namespace: str = "parflow_parflow", k: int = 3) -> list:
    """Search OKTIMAS memory for parflow/parflow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def parflow_parflow_get_info() -> dict:
    """Return parflow/parflow integration info for discovery/registry."""
    return {
        "name": "parflow/parflow",
        "repo": "https://github.com/parflow/parflow",
        "license": "unverified",
        "kind": "adapter",
        "available": _PARFLOW_PARFLOW_AVAILABLE,
        "load_error": _PARFLOW_PARFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_parflow_parflow_available",
            "parflow_parflow_memory_add",
            "parflow_parflow_memory_search",
        ],
    }


__all__ = [
    "is_parflow_parflow_available",
    "parflow_parflow_memory_add",
    "parflow_parflow_memory_search",
    "parflow_parflow_get_info",
]

if _PARFLOW_PARFLOW_AVAILABLE:
    _logger.info("parflow/parflow adapter configured")
else:
    _logger.debug("parflow/parflow adapter not configured")
