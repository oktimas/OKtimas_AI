"""BioBERT integration for OKTIMAS.

BioBERT (unverified) [965] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dmis-lab/biobert

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BIOBERT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIOBERT_ENDPOINT = _val
        break
_BIOBERT_AVAILABLE = bool(_BIOBERT_ENDPOINT)
_BIOBERT_IMPORT_ERROR = None if _BIOBERT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BioBERT adapter"
)


_logger = logging.getLogger("oktimas.biobert")


def is_biobert_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIOBERT_AVAILABLE


def biobert_memory_add(text: str, namespace: str = "biobert") -> str:
    """Store a note in the OKTIMAS memory layer under the BioBERT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def biobert_memory_search(query: str, namespace: str = "biobert", k: int = 3) -> list:
    """Search OKTIMAS memory for BioBERT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def biobert_get_info() -> dict:
    """Return BioBERT integration info for discovery/registry."""
    return {
        "name": "BioBERT",
        "repo": "https://github.com/dmis-lab/biobert",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIOBERT_AVAILABLE,
        "load_error": _BIOBERT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_biobert_available",
            "biobert_memory_add",
            "biobert_memory_search",
        ],
    }


__all__ = [
    "is_biobert_available",
    "biobert_memory_add",
    "biobert_memory_search",
    "biobert_get_info",
]

if _BIOBERT_AVAILABLE:
    _logger.info("BioBERT adapter configured")
else:
    _logger.debug("BioBERT adapter not configured")
