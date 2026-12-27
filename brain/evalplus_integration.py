"""EvalPlus integration for OKTIMAS.

EvalPlus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evalplus/evalplus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVALPLUS_URL',)
_EVALPLUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVALPLUS_ENDPOINT = _val
        break
_EVALPLUS_AVAILABLE = bool(_EVALPLUS_ENDPOINT)
_EVALPLUS_IMPORT_ERROR = None if _EVALPLUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EvalPlus adapter"
)


_logger = logging.getLogger("oktimas.evalplus")


def is_evalplus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVALPLUS_AVAILABLE


def evalplus_memory_add(text: str, namespace: str = "evalplus") -> str:
    """Store a note in the OKTIMAS memory layer under the EvalPlus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evalplus_memory_search(query: str, namespace: str = "evalplus", k: int = 3) -> list:
    """Search OKTIMAS memory for EvalPlus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evalplus_get_info() -> dict:
    """Return EvalPlus integration info for discovery/registry."""
    return {
        "name": "EvalPlus",
        "repo": "https://github.com/evalplus/evalplus",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVALPLUS_AVAILABLE,
        "load_error": _EVALPLUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evalplus_available",
            "evalplus_memory_add",
            "evalplus_memory_search",
        ],
    }


__all__ = [
    "is_evalplus_available",
    "evalplus_memory_add",
    "evalplus_memory_search",
    "evalplus_get_info",
]

if _EVALPLUS_AVAILABLE:
    _logger.info("EvalPlus adapter configured")
else:
    _logger.debug("EvalPlus adapter not configured")
