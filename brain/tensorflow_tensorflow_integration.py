"""tensorflow integration for OKTIMAS.

tensorflow (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tensorflow/tensorflow

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENSORFLOW_TENSORFLOW_URL',)
_TENSORFLOW_TENSORFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENSORFLOW_TENSORFLOW_ENDPOINT = _val
        break
_TENSORFLOW_TENSORFLOW_AVAILABLE = bool(_TENSORFLOW_TENSORFLOW_ENDPOINT)
_TENSORFLOW_TENSORFLOW_IMPORT_ERROR = None if _TENSORFLOW_TENSORFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tensorflow adapter"
)


_logger = logging.getLogger("oktimas.tensorflow_tensorflow")


def is_tensorflow_tensorflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENSORFLOW_TENSORFLOW_AVAILABLE


def tensorflow_tensorflow_memory_add(text: str, namespace: str = "tensorflow_tensorflow") -> str:
    """Store a note in the OKTIMAS memory layer under the tensorflow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tensorflow_tensorflow_memory_search(query: str, namespace: str = "tensorflow_tensorflow", k: int = 3) -> list:
    """Search OKTIMAS memory for tensorflow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tensorflow_tensorflow_get_info() -> dict:
    """Return tensorflow integration info for discovery/registry."""
    return {
        "name": "tensorflow",
        "repo": "https://github.com/tensorflow/tensorflow",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _TENSORFLOW_TENSORFLOW_AVAILABLE,
        "load_error": _TENSORFLOW_TENSORFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tensorflow_tensorflow_available",
            "tensorflow_tensorflow_memory_add",
            "tensorflow_tensorflow_memory_search",
        ],
    }


__all__ = [
    "is_tensorflow_tensorflow_available",
    "tensorflow_tensorflow_memory_add",
    "tensorflow_tensorflow_memory_search",
    "tensorflow_tensorflow_get_info",
]

if _TENSORFLOW_TENSORFLOW_AVAILABLE:
    _logger.info("tensorflow adapter configured")
else:
    _logger.debug("tensorflow adapter not configured")
