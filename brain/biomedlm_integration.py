"""BioMedLM integration for OKTIMAS.

BioMedLM (unverified) [967] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stanford-crfm/BioMedLM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BIOMEDLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIOMEDLM_ENDPOINT = _val
        break
_BIOMEDLM_AVAILABLE = bool(_BIOMEDLM_ENDPOINT)
_BIOMEDLM_IMPORT_ERROR = None if _BIOMEDLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BioMedLM adapter"
)


_logger = logging.getLogger("oktimas.biomedlm")


def is_biomedlm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIOMEDLM_AVAILABLE


def biomedlm_memory_add(text: str, namespace: str = "biomedlm") -> str:
    """Store a note in the OKTIMAS memory layer under the BioMedLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def biomedlm_memory_search(query: str, namespace: str = "biomedlm", k: int = 3) -> list:
    """Search OKTIMAS memory for BioMedLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def biomedlm_get_info() -> dict:
    """Return BioMedLM integration info for discovery/registry."""
    return {
        "name": "BioMedLM",
        "repo": "https://github.com/stanford-crfm/BioMedLM",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIOMEDLM_AVAILABLE,
        "load_error": _BIOMEDLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_biomedlm_available",
            "biomedlm_memory_add",
            "biomedlm_memory_search",
        ],
    }


__all__ = [
    "is_biomedlm_available",
    "biomedlm_memory_add",
    "biomedlm_memory_search",
    "biomedlm_get_info",
]

if _BIOMEDLM_AVAILABLE:
    _logger.info("BioMedLM adapter configured")
else:
    _logger.debug("BioMedLM adapter not configured")
