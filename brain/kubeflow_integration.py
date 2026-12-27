"""Kubeflow integration for OKTIMAS.

Kubeflow (Apache-2.0) [B328] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubeflow/kubeflow

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUBEFLOW_DIR',)
_KUBEFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBEFLOW_ENDPOINT = _val
        break
_KUBEFLOW_AVAILABLE = bool(_KUBEFLOW_ENDPOINT)
_KUBEFLOW_IMPORT_ERROR = None if _KUBEFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kubeflow adapter"
)


_logger = logging.getLogger("oktimas.kubeflow")


def is_kubeflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBEFLOW_AVAILABLE


def kubeflow_memory_add(text: str, namespace: str = "kubeflow") -> str:
    """Store a note in the OKTIMAS memory layer under the Kubeflow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubeflow_memory_search(query: str, namespace: str = "kubeflow", k: int = 3) -> list:
    """Search OKTIMAS memory for Kubeflow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubeflow_get_info() -> dict:
    """Return Kubeflow integration info for discovery/registry."""
    return {
        "name": "Kubeflow",
        "repo": "https://github.com/kubeflow/kubeflow",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _KUBEFLOW_AVAILABLE,
        "load_error": _KUBEFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubeflow_available",
            "kubeflow_memory_add",
            "kubeflow_memory_search",
        ],
    }


__all__ = [
    "is_kubeflow_available",
    "kubeflow_memory_add",
    "kubeflow_memory_search",
    "kubeflow_get_info",
]

if _KUBEFLOW_AVAILABLE:
    _logger.info("Kubeflow adapter configured")
else:
    _logger.debug("Kubeflow adapter not configured")
