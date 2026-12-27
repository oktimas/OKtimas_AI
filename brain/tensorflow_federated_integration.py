"""TensorFlow Federated integration for OKTIMAS.

TensorFlow Federated (unverified) [409] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-parfait/tensorflow-federated

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENSORFLOW_FEDERATED_URL',)
_TENSORFLOW_FEDERATED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENSORFLOW_FEDERATED_ENDPOINT = _val
        break
_TENSORFLOW_FEDERATED_AVAILABLE = bool(_TENSORFLOW_FEDERATED_ENDPOINT)
_TENSORFLOW_FEDERATED_IMPORT_ERROR = None if _TENSORFLOW_FEDERATED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TensorFlow Federated adapter"
)


_logger = logging.getLogger("oktimas.tensorflow_federated")


def is_tensorflow_federated_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENSORFLOW_FEDERATED_AVAILABLE


def tensorflow_federated_memory_add(text: str, namespace: str = "tensorflow_federated") -> str:
    """Store a note in the OKTIMAS memory layer under the TensorFlow Federated namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tensorflow_federated_memory_search(query: str, namespace: str = "tensorflow_federated", k: int = 3) -> list:
    """Search OKTIMAS memory for TensorFlow Federated notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tensorflow_federated_get_info() -> dict:
    """Return TensorFlow Federated integration info for discovery/registry."""
    return {
        "name": "TensorFlow Federated",
        "repo": "https://github.com/google-parfait/tensorflow-federated",
        "license": "unverified",
        "kind": "adapter",
        "available": _TENSORFLOW_FEDERATED_AVAILABLE,
        "load_error": _TENSORFLOW_FEDERATED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tensorflow_federated_available",
            "tensorflow_federated_memory_add",
            "tensorflow_federated_memory_search",
        ],
    }


__all__ = [
    "is_tensorflow_federated_available",
    "tensorflow_federated_memory_add",
    "tensorflow_federated_memory_search",
    "tensorflow_federated_get_info",
]

if _TENSORFLOW_FEDERATED_AVAILABLE:
    _logger.info("TensorFlow Federated adapter configured")
else:
    _logger.debug("TensorFlow Federated adapter not configured")
