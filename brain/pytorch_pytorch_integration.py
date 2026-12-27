"""pytorch integration for OKTIMAS.

pytorch (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pytorch/pytorch

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYTORCH_PYTORCH_URL',)
_PYTORCH_PYTORCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTORCH_PYTORCH_ENDPOINT = _val
        break
_PYTORCH_PYTORCH_AVAILABLE = bool(_PYTORCH_PYTORCH_ENDPOINT)
_PYTORCH_PYTORCH_IMPORT_ERROR = None if _PYTORCH_PYTORCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pytorch adapter"
)


_logger = logging.getLogger("oktimas.pytorch_pytorch")


def is_pytorch_pytorch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTORCH_PYTORCH_AVAILABLE


def pytorch_pytorch_memory_add(text: str, namespace: str = "pytorch_pytorch") -> str:
    """Store a note in the OKTIMAS memory layer under the pytorch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytorch_pytorch_memory_search(query: str, namespace: str = "pytorch_pytorch", k: int = 3) -> list:
    """Search OKTIMAS memory for pytorch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytorch_pytorch_get_info() -> dict:
    """Return pytorch integration info for discovery/registry."""
    return {
        "name": "pytorch",
        "repo": "https://github.com/pytorch/pytorch",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _PYTORCH_PYTORCH_AVAILABLE,
        "load_error": _PYTORCH_PYTORCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pytorch_pytorch_available",
            "pytorch_pytorch_memory_add",
            "pytorch_pytorch_memory_search",
        ],
    }


__all__ = [
    "is_pytorch_pytorch_available",
    "pytorch_pytorch_memory_add",
    "pytorch_pytorch_memory_search",
    "pytorch_pytorch_get_info",
]

if _PYTORCH_PYTORCH_AVAILABLE:
    _logger.info("pytorch adapter configured")
else:
    _logger.debug("pytorch adapter not configured")
