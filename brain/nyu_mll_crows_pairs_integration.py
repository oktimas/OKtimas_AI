"""nyu-mll/crows-pairs integration for OKTIMAS.

nyu-mll/crows-pairs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nyu-mll/crows-pairs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NYU_MLL_CROWS_PAIRS_URL',)
_NYU_MLL_CROWS_PAIRS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NYU_MLL_CROWS_PAIRS_ENDPOINT = _val
        break
_NYU_MLL_CROWS_PAIRS_AVAILABLE = bool(_NYU_MLL_CROWS_PAIRS_ENDPOINT)
_NYU_MLL_CROWS_PAIRS_IMPORT_ERROR = None if _NYU_MLL_CROWS_PAIRS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nyu-mll/crows-pairs adapter"
)


_logger = logging.getLogger("oktimas.nyu_mll_crows_pairs")


def is_nyu_mll_crows_pairs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NYU_MLL_CROWS_PAIRS_AVAILABLE


def nyu_mll_crows_pairs_memory_add(text: str, namespace: str = "nyu_mll_crows_pairs") -> str:
    """Store a note in the OKTIMAS memory layer under the nyu-mll/crows-pairs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nyu_mll_crows_pairs_memory_search(query: str, namespace: str = "nyu_mll_crows_pairs", k: int = 3) -> list:
    """Search OKTIMAS memory for nyu-mll/crows-pairs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nyu_mll_crows_pairs_get_info() -> dict:
    """Return nyu-mll/crows-pairs integration info for discovery/registry."""
    return {
        "name": "nyu-mll/crows-pairs",
        "repo": "https://github.com/nyu-mll/crows-pairs",
        "license": "unverified",
        "kind": "adapter",
        "available": _NYU_MLL_CROWS_PAIRS_AVAILABLE,
        "load_error": _NYU_MLL_CROWS_PAIRS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nyu_mll_crows_pairs_available",
            "nyu_mll_crows_pairs_memory_add",
            "nyu_mll_crows_pairs_memory_search",
        ],
    }


__all__ = [
    "is_nyu_mll_crows_pairs_available",
    "nyu_mll_crows_pairs_memory_add",
    "nyu_mll_crows_pairs_memory_search",
    "nyu_mll_crows_pairs_get_info",
]

if _NYU_MLL_CROWS_PAIRS_AVAILABLE:
    _logger.info("nyu-mll/crows-pairs adapter configured")
else:
    _logger.debug("nyu-mll/crows-pairs adapter not configured")
