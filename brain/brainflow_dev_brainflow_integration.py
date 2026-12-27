"""brainflow integration for OKTIMAS.

brainflow (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/brainflow-dev/brainflow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRAINFLOW_DEV_BRAINFLOW_URL',)
_BRAINFLOW_DEV_BRAINFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRAINFLOW_DEV_BRAINFLOW_ENDPOINT = _val
        break
_BRAINFLOW_DEV_BRAINFLOW_AVAILABLE = bool(_BRAINFLOW_DEV_BRAINFLOW_ENDPOINT)
_BRAINFLOW_DEV_BRAINFLOW_IMPORT_ERROR = None if _BRAINFLOW_DEV_BRAINFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the brainflow adapter"
)


_logger = logging.getLogger("oktimas.brainflow_dev_brainflow")


def is_brainflow_dev_brainflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRAINFLOW_DEV_BRAINFLOW_AVAILABLE


def brainflow_dev_brainflow_memory_add(text: str, namespace: str = "brainflow_dev_brainflow") -> str:
    """Store a note in the OKTIMAS memory layer under the brainflow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def brainflow_dev_brainflow_memory_search(query: str, namespace: str = "brainflow_dev_brainflow", k: int = 3) -> list:
    """Search OKTIMAS memory for brainflow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def brainflow_dev_brainflow_get_info() -> dict:
    """Return brainflow integration info for discovery/registry."""
    return {
        "name": "brainflow",
        "repo": "https://github.com/brainflow-dev/brainflow",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRAINFLOW_DEV_BRAINFLOW_AVAILABLE,
        "load_error": _BRAINFLOW_DEV_BRAINFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_brainflow_dev_brainflow_available",
            "brainflow_dev_brainflow_memory_add",
            "brainflow_dev_brainflow_memory_search",
        ],
    }


__all__ = [
    "is_brainflow_dev_brainflow_available",
    "brainflow_dev_brainflow_memory_add",
    "brainflow_dev_brainflow_memory_search",
    "brainflow_dev_brainflow_get_info",
]

if _BRAINFLOW_DEV_BRAINFLOW_AVAILABLE:
    _logger.info("brainflow adapter configured")
else:
    _logger.debug("brainflow adapter not configured")
