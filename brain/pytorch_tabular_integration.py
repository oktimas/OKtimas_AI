"""PyTorch Tabular integration for OKTIMAS.

PyTorch Tabular (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/manujosephv/pytorch_tabular

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYTORCH_TABULAR_URL',)
_PYTORCH_TABULAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTORCH_TABULAR_ENDPOINT = _val
        break
_PYTORCH_TABULAR_AVAILABLE = bool(_PYTORCH_TABULAR_ENDPOINT)
_PYTORCH_TABULAR_IMPORT_ERROR = None if _PYTORCH_TABULAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PyTorch Tabular adapter"
)


_logger = logging.getLogger("oktimas.pytorch_tabular")


def is_pytorch_tabular_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTORCH_TABULAR_AVAILABLE


def pytorch_tabular_memory_add(text: str, namespace: str = "pytorch_tabular") -> str:
    """Store a note in the OKTIMAS memory layer under the PyTorch Tabular namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytorch_tabular_memory_search(query: str, namespace: str = "pytorch_tabular", k: int = 3) -> list:
    """Search OKTIMAS memory for PyTorch Tabular notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytorch_tabular_get_info() -> dict:
    """Return PyTorch Tabular integration info for discovery/registry."""
    return {
        "name": "PyTorch Tabular",
        "repo": "https://github.com/manujosephv/pytorch_tabular",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYTORCH_TABULAR_AVAILABLE,
        "load_error": _PYTORCH_TABULAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pytorch_tabular_available",
            "pytorch_tabular_memory_add",
            "pytorch_tabular_memory_search",
        ],
    }


__all__ = [
    "is_pytorch_tabular_available",
    "pytorch_tabular_memory_add",
    "pytorch_tabular_memory_search",
    "pytorch_tabular_get_info",
]

if _PYTORCH_TABULAR_AVAILABLE:
    _logger.info("PyTorch Tabular adapter configured")
else:
    _logger.debug("PyTorch Tabular adapter not configured")
