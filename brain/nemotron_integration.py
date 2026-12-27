"""Nemotron integration for OKTIMAS.

Nemotron (Apache-2.0) [116] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA-NeMo/Nemotron

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEMOTRON_URL',)
_NEMOTRON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEMOTRON_ENDPOINT = _val
        break
_NEMOTRON_AVAILABLE = bool(_NEMOTRON_ENDPOINT)
_NEMOTRON_IMPORT_ERROR = None if _NEMOTRON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nemotron adapter"
)


_logger = logging.getLogger("oktimas.nemotron")


def is_nemotron_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEMOTRON_AVAILABLE


def nemotron_memory_add(text: str, namespace: str = "nemotron") -> str:
    """Store a note in the OKTIMAS memory layer under the Nemotron namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nemotron_memory_search(query: str, namespace: str = "nemotron", k: int = 3) -> list:
    """Search OKTIMAS memory for Nemotron notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nemotron_get_info() -> dict:
    """Return Nemotron integration info for discovery/registry."""
    return {
        "name": "Nemotron",
        "repo": "https://github.com/NVIDIA-NeMo/Nemotron",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _NEMOTRON_AVAILABLE,
        "load_error": _NEMOTRON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nemotron_available",
            "nemotron_memory_add",
            "nemotron_memory_search",
        ],
    }


__all__ = [
    "is_nemotron_available",
    "nemotron_memory_add",
    "nemotron_memory_search",
    "nemotron_get_info",
]

if _NEMOTRON_AVAILABLE:
    _logger.info("Nemotron adapter configured")
else:
    _logger.debug("Nemotron adapter not configured")
