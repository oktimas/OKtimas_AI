"""ragas integration for OKTIMAS.

ragas (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vibrantlabsai/ragas

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIBRANTLABSAI_RAGAS_URL',)
_VIBRANTLABSAI_RAGAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIBRANTLABSAI_RAGAS_ENDPOINT = _val
        break
_VIBRANTLABSAI_RAGAS_AVAILABLE = bool(_VIBRANTLABSAI_RAGAS_ENDPOINT)
_VIBRANTLABSAI_RAGAS_IMPORT_ERROR = None if _VIBRANTLABSAI_RAGAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ragas adapter"
)


_logger = logging.getLogger("oktimas.vibrantlabsai_ragas")


def is_vibrantlabsai_ragas_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIBRANTLABSAI_RAGAS_AVAILABLE


def vibrantlabsai_ragas_memory_add(text: str, namespace: str = "vibrantlabsai_ragas") -> str:
    """Store a note in the OKTIMAS memory layer under the ragas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vibrantlabsai_ragas_memory_search(query: str, namespace: str = "vibrantlabsai_ragas", k: int = 3) -> list:
    """Search OKTIMAS memory for ragas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vibrantlabsai_ragas_get_info() -> dict:
    """Return ragas integration info for discovery/registry."""
    return {
        "name": "ragas",
        "repo": "https://github.com/vibrantlabsai/ragas",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _VIBRANTLABSAI_RAGAS_AVAILABLE,
        "load_error": _VIBRANTLABSAI_RAGAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vibrantlabsai_ragas_available",
            "vibrantlabsai_ragas_memory_add",
            "vibrantlabsai_ragas_memory_search",
        ],
    }


__all__ = [
    "is_vibrantlabsai_ragas_available",
    "vibrantlabsai_ragas_memory_add",
    "vibrantlabsai_ragas_memory_search",
    "vibrantlabsai_ragas_get_info",
]

if _VIBRANTLABSAI_RAGAS_AVAILABLE:
    _logger.info("ragas adapter configured")
else:
    _logger.debug("ragas adapter not configured")
