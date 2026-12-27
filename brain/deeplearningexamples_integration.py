"""DeepLearningExamples integration for OKTIMAS.

DeepLearningExamples (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/DeepLearningExamples

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPLEARNINGEXAMPLES_URL',)
_DEEPLEARNINGEXAMPLES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPLEARNINGEXAMPLES_ENDPOINT = _val
        break
_DEEPLEARNINGEXAMPLES_AVAILABLE = bool(_DEEPLEARNINGEXAMPLES_ENDPOINT)
_DEEPLEARNINGEXAMPLES_IMPORT_ERROR = None if _DEEPLEARNINGEXAMPLES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepLearningExamples adapter"
)


_logger = logging.getLogger("oktimas.deeplearningexamples")


def is_deeplearningexamples_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPLEARNINGEXAMPLES_AVAILABLE


def deeplearningexamples_memory_add(text: str, namespace: str = "deeplearningexamples") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepLearningExamples namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deeplearningexamples_memory_search(query: str, namespace: str = "deeplearningexamples", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepLearningExamples notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deeplearningexamples_get_info() -> dict:
    """Return DeepLearningExamples integration info for discovery/registry."""
    return {
        "name": "DeepLearningExamples",
        "repo": "https://github.com/NVIDIA/DeepLearningExamples",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPLEARNINGEXAMPLES_AVAILABLE,
        "load_error": _DEEPLEARNINGEXAMPLES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deeplearningexamples_available",
            "deeplearningexamples_memory_add",
            "deeplearningexamples_memory_search",
        ],
    }


__all__ = [
    "is_deeplearningexamples_available",
    "deeplearningexamples_memory_add",
    "deeplearningexamples_memory_search",
    "deeplearningexamples_get_info",
]

if _DEEPLEARNINGEXAMPLES_AVAILABLE:
    _logger.info("DeepLearningExamples adapter configured")
else:
    _logger.debug("DeepLearningExamples adapter not configured")
