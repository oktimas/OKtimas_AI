"""nyu-mll/jiant integration for OKTIMAS.

nyu-mll/jiant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nyu-mll/jiant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NYU_MLL_JIANT_URL',)
_NYU_MLL_JIANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NYU_MLL_JIANT_ENDPOINT = _val
        break
_NYU_MLL_JIANT_AVAILABLE = bool(_NYU_MLL_JIANT_ENDPOINT)
_NYU_MLL_JIANT_IMPORT_ERROR = None if _NYU_MLL_JIANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nyu-mll/jiant adapter"
)


_logger = logging.getLogger("oktimas.nyu_mll_jiant")


def is_nyu_mll_jiant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NYU_MLL_JIANT_AVAILABLE


def nyu_mll_jiant_memory_add(text: str, namespace: str = "nyu_mll_jiant") -> str:
    """Store a note in the OKTIMAS memory layer under the nyu-mll/jiant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nyu_mll_jiant_memory_search(query: str, namespace: str = "nyu_mll_jiant", k: int = 3) -> list:
    """Search OKTIMAS memory for nyu-mll/jiant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nyu_mll_jiant_get_info() -> dict:
    """Return nyu-mll/jiant integration info for discovery/registry."""
    return {
        "name": "nyu-mll/jiant",
        "repo": "https://github.com/nyu-mll/jiant",
        "license": "unverified",
        "kind": "adapter",
        "available": _NYU_MLL_JIANT_AVAILABLE,
        "load_error": _NYU_MLL_JIANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nyu_mll_jiant_available",
            "nyu_mll_jiant_memory_add",
            "nyu_mll_jiant_memory_search",
        ],
    }


__all__ = [
    "is_nyu_mll_jiant_available",
    "nyu_mll_jiant_memory_add",
    "nyu_mll_jiant_memory_search",
    "nyu_mll_jiant_get_info",
]

if _NYU_MLL_JIANT_AVAILABLE:
    _logger.info("nyu-mll/jiant adapter configured")
else:
    _logger.debug("nyu-mll/jiant adapter not configured")
