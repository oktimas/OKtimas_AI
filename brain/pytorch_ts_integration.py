"""PyTorch-TS integration for OKTIMAS.

PyTorch-TS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zalandoresearch/pytorch-ts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYTORCH_TS_URL',)
_PYTORCH_TS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTORCH_TS_ENDPOINT = _val
        break
_PYTORCH_TS_AVAILABLE = bool(_PYTORCH_TS_ENDPOINT)
_PYTORCH_TS_IMPORT_ERROR = None if _PYTORCH_TS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PyTorch-TS adapter"
)


_logger = logging.getLogger("oktimas.pytorch_ts")


def is_pytorch_ts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTORCH_TS_AVAILABLE


def pytorch_ts_memory_add(text: str, namespace: str = "pytorch_ts") -> str:
    """Store a note in the OKTIMAS memory layer under the PyTorch-TS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytorch_ts_memory_search(query: str, namespace: str = "pytorch_ts", k: int = 3) -> list:
    """Search OKTIMAS memory for PyTorch-TS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytorch_ts_get_info() -> dict:
    """Return PyTorch-TS integration info for discovery/registry."""
    return {
        "name": "PyTorch-TS",
        "repo": "https://github.com/zalandoresearch/pytorch-ts",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYTORCH_TS_AVAILABLE,
        "load_error": _PYTORCH_TS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pytorch_ts_available",
            "pytorch_ts_memory_add",
            "pytorch_ts_memory_search",
        ],
    }


__all__ = [
    "is_pytorch_ts_available",
    "pytorch_ts_memory_add",
    "pytorch_ts_memory_search",
    "pytorch_ts_get_info",
]

if _PYTORCH_TS_AVAILABLE:
    _logger.info("PyTorch-TS adapter configured")
else:
    _logger.debug("PyTorch-TS adapter not configured")
