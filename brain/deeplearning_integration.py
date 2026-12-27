"""DeepLearning integration for OKTIMAS.

DeepLearning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Mikoto10032/DeepLearning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPLEARNING_URL',)
_DEEPLEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPLEARNING_ENDPOINT = _val
        break
_DEEPLEARNING_AVAILABLE = bool(_DEEPLEARNING_ENDPOINT)
_DEEPLEARNING_IMPORT_ERROR = None if _DEEPLEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepLearning adapter"
)


_logger = logging.getLogger("oktimas.deeplearning")


def is_deeplearning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPLEARNING_AVAILABLE


def deeplearning_memory_add(text: str, namespace: str = "deeplearning") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepLearning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deeplearning_memory_search(query: str, namespace: str = "deeplearning", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepLearning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deeplearning_get_info() -> dict:
    """Return DeepLearning integration info for discovery/registry."""
    return {
        "name": "DeepLearning",
        "repo": "https://github.com/Mikoto10032/DeepLearning",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPLEARNING_AVAILABLE,
        "load_error": _DEEPLEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deeplearning_available",
            "deeplearning_memory_add",
            "deeplearning_memory_search",
        ],
    }


__all__ = [
    "is_deeplearning_available",
    "deeplearning_memory_add",
    "deeplearning_memory_search",
    "deeplearning_get_info",
]

if _DEEPLEARNING_AVAILABLE:
    _logger.info("DeepLearning adapter configured")
else:
    _logger.debug("DeepLearning adapter not configured")
