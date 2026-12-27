"""NeMo Curator integration for OKTIMAS.

NeMo Curator (unverified) [357] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA-NeMo/Curator

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEMO_CURATOR_URL',)
_NEMO_CURATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEMO_CURATOR_ENDPOINT = _val
        break
_NEMO_CURATOR_AVAILABLE = bool(_NEMO_CURATOR_ENDPOINT)
_NEMO_CURATOR_IMPORT_ERROR = None if _NEMO_CURATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NeMo Curator adapter"
)


_logger = logging.getLogger("oktimas.nemo_curator")


def is_nemo_curator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEMO_CURATOR_AVAILABLE


def nemo_curator_memory_add(text: str, namespace: str = "nemo_curator") -> str:
    """Store a note in the OKTIMAS memory layer under the NeMo Curator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nemo_curator_memory_search(query: str, namespace: str = "nemo_curator", k: int = 3) -> list:
    """Search OKTIMAS memory for NeMo Curator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nemo_curator_get_info() -> dict:
    """Return NeMo Curator integration info for discovery/registry."""
    return {
        "name": "NeMo Curator",
        "repo": "https://github.com/NVIDIA-NeMo/Curator",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEMO_CURATOR_AVAILABLE,
        "load_error": _NEMO_CURATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nemo_curator_available",
            "nemo_curator_memory_add",
            "nemo_curator_memory_search",
        ],
    }


__all__ = [
    "is_nemo_curator_available",
    "nemo_curator_memory_add",
    "nemo_curator_memory_search",
    "nemo_curator_get_info",
]

if _NEMO_CURATOR_AVAILABLE:
    _logger.info("NeMo Curator adapter configured")
else:
    _logger.debug("NeMo Curator adapter not configured")
