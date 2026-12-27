"""Dive-into-DL-PyTorch integration for OKTIMAS.

Dive-into-DL-PyTorch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ShusenTang/Dive-into-DL-PyTorch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIVE_INTO_DL_PYTORCH_URL',)
_DIVE_INTO_DL_PYTORCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIVE_INTO_DL_PYTORCH_ENDPOINT = _val
        break
_DIVE_INTO_DL_PYTORCH_AVAILABLE = bool(_DIVE_INTO_DL_PYTORCH_ENDPOINT)
_DIVE_INTO_DL_PYTORCH_IMPORT_ERROR = None if _DIVE_INTO_DL_PYTORCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dive-into-DL-PyTorch adapter"
)


_logger = logging.getLogger("oktimas.dive_into_dl_pytorch")


def is_dive_into_dl_pytorch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIVE_INTO_DL_PYTORCH_AVAILABLE


def dive_into_dl_pytorch_memory_add(text: str, namespace: str = "dive_into_dl_pytorch") -> str:
    """Store a note in the OKTIMAS memory layer under the Dive-into-DL-PyTorch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dive_into_dl_pytorch_memory_search(query: str, namespace: str = "dive_into_dl_pytorch", k: int = 3) -> list:
    """Search OKTIMAS memory for Dive-into-DL-PyTorch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dive_into_dl_pytorch_get_info() -> dict:
    """Return Dive-into-DL-PyTorch integration info for discovery/registry."""
    return {
        "name": "Dive-into-DL-PyTorch",
        "repo": "https://github.com/ShusenTang/Dive-into-DL-PyTorch",
        "license": "unverified",
        "kind": "adapter",
        "available": _DIVE_INTO_DL_PYTORCH_AVAILABLE,
        "load_error": _DIVE_INTO_DL_PYTORCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dive_into_dl_pytorch_available",
            "dive_into_dl_pytorch_memory_add",
            "dive_into_dl_pytorch_memory_search",
        ],
    }


__all__ = [
    "is_dive_into_dl_pytorch_available",
    "dive_into_dl_pytorch_memory_add",
    "dive_into_dl_pytorch_memory_search",
    "dive_into_dl_pytorch_get_info",
]

if _DIVE_INTO_DL_PYTORCH_AVAILABLE:
    _logger.info("Dive-into-DL-PyTorch adapter configured")
else:
    _logger.debug("Dive-into-DL-PyTorch adapter not configured")
