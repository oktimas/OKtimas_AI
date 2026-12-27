"""vit-pytorch integration for OKTIMAS.

vit-pytorch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lucidrains/vit-pytorch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIT_PYTORCH_URL',)
_VIT_PYTORCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIT_PYTORCH_ENDPOINT = _val
        break
_VIT_PYTORCH_AVAILABLE = bool(_VIT_PYTORCH_ENDPOINT)
_VIT_PYTORCH_IMPORT_ERROR = None if _VIT_PYTORCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vit-pytorch adapter"
)


_logger = logging.getLogger("oktimas.vit_pytorch")


def is_vit_pytorch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIT_PYTORCH_AVAILABLE


def vit_pytorch_memory_add(text: str, namespace: str = "vit_pytorch") -> str:
    """Store a note in the OKTIMAS memory layer under the vit-pytorch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vit_pytorch_memory_search(query: str, namespace: str = "vit_pytorch", k: int = 3) -> list:
    """Search OKTIMAS memory for vit-pytorch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vit_pytorch_get_info() -> dict:
    """Return vit-pytorch integration info for discovery/registry."""
    return {
        "name": "vit-pytorch",
        "repo": "https://github.com/lucidrains/vit-pytorch",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIT_PYTORCH_AVAILABLE,
        "load_error": _VIT_PYTORCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vit_pytorch_available",
            "vit_pytorch_memory_add",
            "vit_pytorch_memory_search",
        ],
    }


__all__ = [
    "is_vit_pytorch_available",
    "vit_pytorch_memory_add",
    "vit_pytorch_memory_search",
    "vit_pytorch_get_info",
]

if _VIT_PYTORCH_AVAILABLE:
    _logger.info("vit-pytorch adapter configured")
else:
    _logger.debug("vit-pytorch adapter not configured")
