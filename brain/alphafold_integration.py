"""AlphaFold integration for OKTIMAS.

Structure prediction pipeline (heavy, GPU/DB).
https://github.com/google-deepmind/alphafold

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALPHAFOLD_DIR',)
_ALPHAFOLD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALPHAFOLD_ENDPOINT = _val
        break
_ALPHAFOLD_AVAILABLE = bool(_ALPHAFOLD_ENDPOINT)
_ALPHAFOLD_IMPORT_ERROR = None if _ALPHAFOLD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AlphaFold adapter"
)


_logger = logging.getLogger("oktimas.alphafold")


def is_alphafold_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALPHAFOLD_AVAILABLE


def alphafold_memory_add(text: str, namespace: str = "alphafold") -> str:
    """Store a note in the OKTIMAS memory layer under the AlphaFold namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alphafold_memory_search(query: str, namespace: str = "alphafold", k: int = 3) -> list:
    """Search OKTIMAS memory for AlphaFold notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alphafold_get_info() -> dict:
    """Return AlphaFold integration info for discovery/registry."""
    return {
        "name": "AlphaFold",
        "repo": "https://github.com/google-deepmind/alphafold",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ALPHAFOLD_AVAILABLE,
        "load_error": _ALPHAFOLD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_alphafold_available",
            "alphafold_memory_add",
            "alphafold_memory_search",
        ],
    }


__all__ = [
    "is_alphafold_available",
    "alphafold_memory_add",
    "alphafold_memory_search",
    "alphafold_get_info",
]

if _ALPHAFOLD_AVAILABLE:
    _logger.info("AlphaFold adapter configured")
else:
    _logger.debug("AlphaFold adapter not configured")
