"""ASLP-lab/DiffRhythm integration for OKTIMAS.

ASLP-lab/DiffRhythm (Apache-2.0) [1643] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ASLP-lab/DiffRhythm

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIFFRHYTHM_URL',)
_DIFFRHYTHM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIFFRHYTHM_ENDPOINT = _val
        break
_DIFFRHYTHM_AVAILABLE = bool(_DIFFRHYTHM_ENDPOINT)
_DIFFRHYTHM_IMPORT_ERROR = None if _DIFFRHYTHM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ASLP-lab/DiffRhythm adapter"
)


_logger = logging.getLogger("oktimas.diffrhythm")


def is_diffrhythm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIFFRHYTHM_AVAILABLE


def diffrhythm_memory_add(text: str, namespace: str = "diffrhythm") -> str:
    """Store a note in the OKTIMAS memory layer under the ASLP-lab/DiffRhythm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def diffrhythm_memory_search(query: str, namespace: str = "diffrhythm", k: int = 3) -> list:
    """Search OKTIMAS memory for ASLP-lab/DiffRhythm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def diffrhythm_get_info() -> dict:
    """Return ASLP-lab/DiffRhythm integration info for discovery/registry."""
    return {
        "name": "ASLP-lab/DiffRhythm",
        "repo": "https://github.com/ASLP-lab/DiffRhythm",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DIFFRHYTHM_AVAILABLE,
        "load_error": _DIFFRHYTHM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_diffrhythm_available",
            "diffrhythm_memory_add",
            "diffrhythm_memory_search",
        ],
    }


__all__ = [
    "is_diffrhythm_available",
    "diffrhythm_memory_add",
    "diffrhythm_memory_search",
    "diffrhythm_get_info",
]

if _DIFFRHYTHM_AVAILABLE:
    _logger.info("ASLP-lab/DiffRhythm adapter configured")
else:
    _logger.debug("ASLP-lab/DiffRhythm adapter not configured")
