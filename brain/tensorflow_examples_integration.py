"""TensorFlow-Examples integration for OKTIMAS.

TensorFlow-Examples (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aymericdamien/TensorFlow-Examples

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENSORFLOW_EXAMPLES_URL',)
_TENSORFLOW_EXAMPLES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENSORFLOW_EXAMPLES_ENDPOINT = _val
        break
_TENSORFLOW_EXAMPLES_AVAILABLE = bool(_TENSORFLOW_EXAMPLES_ENDPOINT)
_TENSORFLOW_EXAMPLES_IMPORT_ERROR = None if _TENSORFLOW_EXAMPLES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TensorFlow-Examples adapter"
)


_logger = logging.getLogger("oktimas.tensorflow_examples")


def is_tensorflow_examples_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENSORFLOW_EXAMPLES_AVAILABLE


def tensorflow_examples_memory_add(text: str, namespace: str = "tensorflow_examples") -> str:
    """Store a note in the OKTIMAS memory layer under the TensorFlow-Examples namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tensorflow_examples_memory_search(query: str, namespace: str = "tensorflow_examples", k: int = 3) -> list:
    """Search OKTIMAS memory for TensorFlow-Examples notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tensorflow_examples_get_info() -> dict:
    """Return TensorFlow-Examples integration info for discovery/registry."""
    return {
        "name": "TensorFlow-Examples",
        "repo": "https://github.com/aymericdamien/TensorFlow-Examples",
        "license": "unverified",
        "kind": "adapter",
        "available": _TENSORFLOW_EXAMPLES_AVAILABLE,
        "load_error": _TENSORFLOW_EXAMPLES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tensorflow_examples_available",
            "tensorflow_examples_memory_add",
            "tensorflow_examples_memory_search",
        ],
    }


__all__ = [
    "is_tensorflow_examples_available",
    "tensorflow_examples_memory_add",
    "tensorflow_examples_memory_search",
    "tensorflow_examples_get_info",
]

if _TENSORFLOW_EXAMPLES_AVAILABLE:
    _logger.info("TensorFlow-Examples adapter configured")
else:
    _logger.debug("TensorFlow-Examples adapter not configured")
