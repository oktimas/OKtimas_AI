"""Kubeflow Trainer integration for OKTIMAS.

Kubeflow Trainer (unverified) [348] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubeflow/trainer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUBEFLOW_TRAINER_URL',)
_KUBEFLOW_TRAINER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBEFLOW_TRAINER_ENDPOINT = _val
        break
_KUBEFLOW_TRAINER_AVAILABLE = bool(_KUBEFLOW_TRAINER_ENDPOINT)
_KUBEFLOW_TRAINER_IMPORT_ERROR = None if _KUBEFLOW_TRAINER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kubeflow Trainer adapter"
)


_logger = logging.getLogger("oktimas.kubeflow_trainer")


def is_kubeflow_trainer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBEFLOW_TRAINER_AVAILABLE


def kubeflow_trainer_memory_add(text: str, namespace: str = "kubeflow_trainer") -> str:
    """Store a note in the OKTIMAS memory layer under the Kubeflow Trainer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubeflow_trainer_memory_search(query: str, namespace: str = "kubeflow_trainer", k: int = 3) -> list:
    """Search OKTIMAS memory for Kubeflow Trainer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubeflow_trainer_get_info() -> dict:
    """Return Kubeflow Trainer integration info for discovery/registry."""
    return {
        "name": "Kubeflow Trainer",
        "repo": "https://github.com/kubeflow/trainer",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBEFLOW_TRAINER_AVAILABLE,
        "load_error": _KUBEFLOW_TRAINER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubeflow_trainer_available",
            "kubeflow_trainer_memory_add",
            "kubeflow_trainer_memory_search",
        ],
    }


__all__ = [
    "is_kubeflow_trainer_available",
    "kubeflow_trainer_memory_add",
    "kubeflow_trainer_memory_search",
    "kubeflow_trainer_get_info",
]

if _KUBEFLOW_TRAINER_AVAILABLE:
    _logger.info("Kubeflow Trainer adapter configured")
else:
    _logger.debug("Kubeflow Trainer adapter not configured")
