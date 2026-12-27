"""R-Judge integration for OKTIMAS.

R-Judge (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lordog/r-judge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R_JUDGE_URL',)
_R_JUDGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_JUDGE_ENDPOINT = _val
        break
_R_JUDGE_AVAILABLE = bool(_R_JUDGE_ENDPOINT)
_R_JUDGE_IMPORT_ERROR = None if _R_JUDGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the R-Judge adapter"
)


_logger = logging.getLogger("oktimas.r_judge")


def is_r_judge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_JUDGE_AVAILABLE


def r_judge_memory_add(text: str, namespace: str = "r_judge") -> str:
    """Store a note in the OKTIMAS memory layer under the R-Judge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_judge_memory_search(query: str, namespace: str = "r_judge", k: int = 3) -> list:
    """Search OKTIMAS memory for R-Judge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_judge_get_info() -> dict:
    """Return R-Judge integration info for discovery/registry."""
    return {
        "name": "R-Judge",
        "repo": "https://github.com/lordog/r-judge",
        "license": "unverified",
        "kind": "adapter",
        "available": _R_JUDGE_AVAILABLE,
        "load_error": _R_JUDGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_judge_available",
            "r_judge_memory_add",
            "r_judge_memory_search",
        ],
    }


__all__ = [
    "is_r_judge_available",
    "r_judge_memory_add",
    "r_judge_memory_search",
    "r_judge_get_info",
]

if _R_JUDGE_AVAILABLE:
    _logger.info("R-Judge adapter configured")
else:
    _logger.debug("R-Judge adapter not configured")
