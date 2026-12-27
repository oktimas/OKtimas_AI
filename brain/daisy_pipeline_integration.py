"""daisy/pipeline integration for OKTIMAS.

daisy/pipeline (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/daisy/pipeline

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAISY_PIPELINE_URL',)
_DAISY_PIPELINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAISY_PIPELINE_ENDPOINT = _val
        break
_DAISY_PIPELINE_AVAILABLE = bool(_DAISY_PIPELINE_ENDPOINT)
_DAISY_PIPELINE_IMPORT_ERROR = None if _DAISY_PIPELINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the daisy/pipeline adapter"
)


_logger = logging.getLogger("oktimas.daisy_pipeline")


def is_daisy_pipeline_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAISY_PIPELINE_AVAILABLE


def daisy_pipeline_memory_add(text: str, namespace: str = "daisy_pipeline") -> str:
    """Store a note in the OKTIMAS memory layer under the daisy/pipeline namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def daisy_pipeline_memory_search(query: str, namespace: str = "daisy_pipeline", k: int = 3) -> list:
    """Search OKTIMAS memory for daisy/pipeline notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def daisy_pipeline_get_info() -> dict:
    """Return daisy/pipeline integration info for discovery/registry."""
    return {
        "name": "daisy/pipeline",
        "repo": "https://github.com/daisy/pipeline",
        "license": "unverified",
        "kind": "adapter",
        "available": _DAISY_PIPELINE_AVAILABLE,
        "load_error": _DAISY_PIPELINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_daisy_pipeline_available",
            "daisy_pipeline_memory_add",
            "daisy_pipeline_memory_search",
        ],
    }


__all__ = [
    "is_daisy_pipeline_available",
    "daisy_pipeline_memory_add",
    "daisy_pipeline_memory_search",
    "daisy_pipeline_get_info",
]

if _DAISY_PIPELINE_AVAILABLE:
    _logger.info("daisy/pipeline adapter configured")
else:
    _logger.debug("daisy/pipeline adapter not configured")
