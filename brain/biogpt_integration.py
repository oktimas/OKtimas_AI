"""BioGPT integration for OKTIMAS.

BioGPT (unverified) [966] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/BioGPT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BIOGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIOGPT_ENDPOINT = _val
        break
_BIOGPT_AVAILABLE = bool(_BIOGPT_ENDPOINT)
_BIOGPT_IMPORT_ERROR = None if _BIOGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BioGPT adapter"
)


_logger = logging.getLogger("oktimas.biogpt")


def is_biogpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIOGPT_AVAILABLE


def biogpt_memory_add(text: str, namespace: str = "biogpt") -> str:
    """Store a note in the OKTIMAS memory layer under the BioGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def biogpt_memory_search(query: str, namespace: str = "biogpt", k: int = 3) -> list:
    """Search OKTIMAS memory for BioGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def biogpt_get_info() -> dict:
    """Return BioGPT integration info for discovery/registry."""
    return {
        "name": "BioGPT",
        "repo": "https://github.com/microsoft/BioGPT",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIOGPT_AVAILABLE,
        "load_error": _BIOGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_biogpt_available",
            "biogpt_memory_add",
            "biogpt_memory_search",
        ],
    }


__all__ = [
    "is_biogpt_available",
    "biogpt_memory_add",
    "biogpt_memory_search",
    "biogpt_get_info",
]

if _BIOGPT_AVAILABLE:
    _logger.info("BioGPT adapter configured")
else:
    _logger.debug("BioGPT adapter not configured")
