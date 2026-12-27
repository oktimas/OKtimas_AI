"""Nextflow integration for OKTIMAS.

JVM workflow engine via CLI.
https://github.com/nextflow-io/nextflow

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEXTFLOW_BIN',)
_NEXTFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXTFLOW_ENDPOINT = _val
        break
_NEXTFLOW_AVAILABLE = bool(_NEXTFLOW_ENDPOINT)
_NEXTFLOW_IMPORT_ERROR = None if _NEXTFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nextflow adapter"
)


_logger = logging.getLogger("oktimas.nextflow")


def is_nextflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXTFLOW_AVAILABLE


def nextflow_memory_add(text: str, namespace: str = "nextflow") -> str:
    """Store a note in the OKTIMAS memory layer under the Nextflow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nextflow_memory_search(query: str, namespace: str = "nextflow", k: int = 3) -> list:
    """Search OKTIMAS memory for Nextflow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nextflow_get_info() -> dict:
    """Return Nextflow integration info for discovery/registry."""
    return {
        "name": "Nextflow",
        "repo": "https://github.com/nextflow-io/nextflow",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _NEXTFLOW_AVAILABLE,
        "load_error": _NEXTFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nextflow_available",
            "nextflow_memory_add",
            "nextflow_memory_search",
        ],
    }


__all__ = [
    "is_nextflow_available",
    "nextflow_memory_add",
    "nextflow_memory_search",
    "nextflow_get_info",
]

if _NEXTFLOW_AVAILABLE:
    _logger.info("Nextflow adapter configured")
else:
    _logger.debug("Nextflow adapter not configured")
