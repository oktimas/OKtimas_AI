"""ADK Samples integration for OKTIMAS.

ADK Samples (Apache-2.0) [B54] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/adk-samples

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADK_SAMPLES_DIR',)
_ADK_SAMPLES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADK_SAMPLES_ENDPOINT = _val
        break
_ADK_SAMPLES_AVAILABLE = bool(_ADK_SAMPLES_ENDPOINT)
_ADK_SAMPLES_IMPORT_ERROR = None if _ADK_SAMPLES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ADK Samples adapter"
)


_logger = logging.getLogger("oktimas.adk_samples")


def is_adk_samples_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADK_SAMPLES_AVAILABLE


def adk_samples_memory_add(text: str, namespace: str = "adk_samples") -> str:
    """Store a note in the OKTIMAS memory layer under the ADK Samples namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adk_samples_memory_search(query: str, namespace: str = "adk_samples", k: int = 3) -> list:
    """Search OKTIMAS memory for ADK Samples notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adk_samples_get_info() -> dict:
    """Return ADK Samples integration info for discovery/registry."""
    return {
        "name": "ADK Samples",
        "repo": "https://github.com/google/adk-samples",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ADK_SAMPLES_AVAILABLE,
        "load_error": _ADK_SAMPLES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_adk_samples_available",
            "adk_samples_memory_add",
            "adk_samples_memory_search",
        ],
    }


__all__ = [
    "is_adk_samples_available",
    "adk_samples_memory_add",
    "adk_samples_memory_search",
    "adk_samples_get_info",
]

if _ADK_SAMPLES_AVAILABLE:
    _logger.info("ADK Samples adapter configured")
else:
    _logger.debug("ADK Samples adapter not configured")
