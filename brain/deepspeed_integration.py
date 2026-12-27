"""DeepSpeed integration for OKTIMAS.

DeepSpeed (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deepspeedai/DeepSpeed

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPSPEED_URL',)
_DEEPSPEED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPSPEED_ENDPOINT = _val
        break
_DEEPSPEED_AVAILABLE = bool(_DEEPSPEED_ENDPOINT)
_DEEPSPEED_IMPORT_ERROR = None if _DEEPSPEED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepSpeed adapter"
)


_logger = logging.getLogger("oktimas.deepspeed")


def is_deepspeed_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPSPEED_AVAILABLE


def deepspeed_memory_add(text: str, namespace: str = "deepspeed") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepSpeed namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepspeed_memory_search(query: str, namespace: str = "deepspeed", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepSpeed notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepspeed_get_info() -> dict:
    """Return DeepSpeed integration info for discovery/registry."""
    return {
        "name": "DeepSpeed",
        "repo": "https://github.com/deepspeedai/DeepSpeed",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPSPEED_AVAILABLE,
        "load_error": _DEEPSPEED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepspeed_available",
            "deepspeed_memory_add",
            "deepspeed_memory_search",
        ],
    }


__all__ = [
    "is_deepspeed_available",
    "deepspeed_memory_add",
    "deepspeed_memory_search",
    "deepspeed_get_info",
]

if _DEEPSPEED_AVAILABLE:
    _logger.info("DeepSpeed adapter configured")
else:
    _logger.debug("DeepSpeed adapter not configured")
