"""pytorch_geometric integration for OKTIMAS.

pytorch_geometric (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pyg-team/pytorch_geometric

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYTORCH_GEOMETRIC_URL',)
_PYTORCH_GEOMETRIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTORCH_GEOMETRIC_ENDPOINT = _val
        break
_PYTORCH_GEOMETRIC_AVAILABLE = bool(_PYTORCH_GEOMETRIC_ENDPOINT)
_PYTORCH_GEOMETRIC_IMPORT_ERROR = None if _PYTORCH_GEOMETRIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pytorch_geometric adapter"
)


_logger = logging.getLogger("oktimas.pytorch_geometric")


def is_pytorch_geometric_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTORCH_GEOMETRIC_AVAILABLE


def pytorch_geometric_memory_add(text: str, namespace: str = "pytorch_geometric") -> str:
    """Store a note in the OKTIMAS memory layer under the pytorch_geometric namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytorch_geometric_memory_search(query: str, namespace: str = "pytorch_geometric", k: int = 3) -> list:
    """Search OKTIMAS memory for pytorch_geometric notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytorch_geometric_get_info() -> dict:
    """Return pytorch_geometric integration info for discovery/registry."""
    return {
        "name": "pytorch_geometric",
        "repo": "https://github.com/pyg-team/pytorch_geometric",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYTORCH_GEOMETRIC_AVAILABLE,
        "load_error": _PYTORCH_GEOMETRIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pytorch_geometric_available",
            "pytorch_geometric_memory_add",
            "pytorch_geometric_memory_search",
        ],
    }


__all__ = [
    "is_pytorch_geometric_available",
    "pytorch_geometric_memory_add",
    "pytorch_geometric_memory_search",
    "pytorch_geometric_get_info",
]

if _PYTORCH_GEOMETRIC_AVAILABLE:
    _logger.info("pytorch_geometric adapter configured")
else:
    _logger.debug("pytorch_geometric adapter not configured")
