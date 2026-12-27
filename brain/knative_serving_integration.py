"""Knative Serving integration for OKTIMAS.

Knative Serving (unverified) [344] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/knative/serving

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KNATIVE_SERVING_URL',)
_KNATIVE_SERVING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KNATIVE_SERVING_ENDPOINT = _val
        break
_KNATIVE_SERVING_AVAILABLE = bool(_KNATIVE_SERVING_ENDPOINT)
_KNATIVE_SERVING_IMPORT_ERROR = None if _KNATIVE_SERVING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Knative Serving adapter"
)


_logger = logging.getLogger("oktimas.knative_serving")


def is_knative_serving_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KNATIVE_SERVING_AVAILABLE


def knative_serving_memory_add(text: str, namespace: str = "knative_serving") -> str:
    """Store a note in the OKTIMAS memory layer under the Knative Serving namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def knative_serving_memory_search(query: str, namespace: str = "knative_serving", k: int = 3) -> list:
    """Search OKTIMAS memory for Knative Serving notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def knative_serving_get_info() -> dict:
    """Return Knative Serving integration info for discovery/registry."""
    return {
        "name": "Knative Serving",
        "repo": "https://github.com/knative/serving",
        "license": "unverified",
        "kind": "adapter",
        "available": _KNATIVE_SERVING_AVAILABLE,
        "load_error": _KNATIVE_SERVING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_knative_serving_available",
            "knative_serving_memory_add",
            "knative_serving_memory_search",
        ],
    }


__all__ = [
    "is_knative_serving_available",
    "knative_serving_memory_add",
    "knative_serving_memory_search",
    "knative_serving_get_info",
]

if _KNATIVE_SERVING_AVAILABLE:
    _logger.info("Knative Serving adapter configured")
else:
    _logger.debug("Knative Serving adapter not configured")
