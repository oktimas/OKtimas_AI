"""R1-V integration for OKTIMAS.

R1-V (unverified) [105] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/StarsfieldAI/R1-V

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R1_V_URL',)
_R1_V_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R1_V_ENDPOINT = _val
        break
_R1_V_AVAILABLE = bool(_R1_V_ENDPOINT)
_R1_V_IMPORT_ERROR = None if _R1_V_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the R1-V adapter"
)


_logger = logging.getLogger("oktimas.r1_v")


def is_r1_v_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R1_V_AVAILABLE


def r1_v_memory_add(text: str, namespace: str = "r1_v") -> str:
    """Store a note in the OKTIMAS memory layer under the R1-V namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r1_v_memory_search(query: str, namespace: str = "r1_v", k: int = 3) -> list:
    """Search OKTIMAS memory for R1-V notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r1_v_get_info() -> dict:
    """Return R1-V integration info for discovery/registry."""
    return {
        "name": "R1-V",
        "repo": "https://github.com/StarsfieldAI/R1-V",
        "license": "unverified",
        "kind": "adapter",
        "available": _R1_V_AVAILABLE,
        "load_error": _R1_V_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r1_v_available",
            "r1_v_memory_add",
            "r1_v_memory_search",
        ],
    }


__all__ = [
    "is_r1_v_available",
    "r1_v_memory_add",
    "r1_v_memory_search",
    "r1_v_get_info",
]

if _R1_V_AVAILABLE:
    _logger.info("R1-V adapter configured")
else:
    _logger.debug("R1-V adapter not configured")
