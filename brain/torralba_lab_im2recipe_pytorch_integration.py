"""torralba-lab/im2recipe-Pytorch integration for OKTIMAS.

torralba-lab/im2recipe-Pytorch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/torralba-lab/im2recipe-pytorch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TORRALBA_LAB_IM2RECIPE_PYTORCH_URL',)
_TORRALBA_LAB_IM2RECIPE_PYTORCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TORRALBA_LAB_IM2RECIPE_PYTORCH_ENDPOINT = _val
        break
_TORRALBA_LAB_IM2RECIPE_PYTORCH_AVAILABLE = bool(_TORRALBA_LAB_IM2RECIPE_PYTORCH_ENDPOINT)
_TORRALBA_LAB_IM2RECIPE_PYTORCH_IMPORT_ERROR = None if _TORRALBA_LAB_IM2RECIPE_PYTORCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the torralba-lab/im2recipe-Pytorch adapter"
)


_logger = logging.getLogger("oktimas.torralba_lab_im2recipe_pytorch")


def is_torralba_lab_im2recipe_pytorch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TORRALBA_LAB_IM2RECIPE_PYTORCH_AVAILABLE


def torralba_lab_im2recipe_pytorch_memory_add(text: str, namespace: str = "torralba_lab_im2recipe_pytorch") -> str:
    """Store a note in the OKTIMAS memory layer under the torralba-lab/im2recipe-Pytorch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def torralba_lab_im2recipe_pytorch_memory_search(query: str, namespace: str = "torralba_lab_im2recipe_pytorch", k: int = 3) -> list:
    """Search OKTIMAS memory for torralba-lab/im2recipe-Pytorch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def torralba_lab_im2recipe_pytorch_get_info() -> dict:
    """Return torralba-lab/im2recipe-Pytorch integration info for discovery/registry."""
    return {
        "name": "torralba-lab/im2recipe-Pytorch",
        "repo": "https://github.com/torralba-lab/im2recipe-pytorch",
        "license": "unverified",
        "kind": "adapter",
        "available": _TORRALBA_LAB_IM2RECIPE_PYTORCH_AVAILABLE,
        "load_error": _TORRALBA_LAB_IM2RECIPE_PYTORCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_torralba_lab_im2recipe_pytorch_available",
            "torralba_lab_im2recipe_pytorch_memory_add",
            "torralba_lab_im2recipe_pytorch_memory_search",
        ],
    }


__all__ = [
    "is_torralba_lab_im2recipe_pytorch_available",
    "torralba_lab_im2recipe_pytorch_memory_add",
    "torralba_lab_im2recipe_pytorch_memory_search",
    "torralba_lab_im2recipe_pytorch_get_info",
]

if _TORRALBA_LAB_IM2RECIPE_PYTORCH_AVAILABLE:
    _logger.info("torralba-lab/im2recipe-Pytorch adapter configured")
else:
    _logger.debug("torralba-lab/im2recipe-Pytorch adapter not configured")
