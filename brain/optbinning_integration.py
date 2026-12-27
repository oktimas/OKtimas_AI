"""OptBinning integration for OKTIMAS.

OptBinning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/guillermo-navas-palencia/optbinning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPTBINNING_URL',)
_OPTBINNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPTBINNING_ENDPOINT = _val
        break
_OPTBINNING_AVAILABLE = bool(_OPTBINNING_ENDPOINT)
_OPTBINNING_IMPORT_ERROR = None if _OPTBINNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OptBinning adapter"
)


_logger = logging.getLogger("oktimas.optbinning")


def is_optbinning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPTBINNING_AVAILABLE


def optbinning_memory_add(text: str, namespace: str = "optbinning") -> str:
    """Store a note in the OKTIMAS memory layer under the OptBinning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def optbinning_memory_search(query: str, namespace: str = "optbinning", k: int = 3) -> list:
    """Search OKTIMAS memory for OptBinning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def optbinning_get_info() -> dict:
    """Return OptBinning integration info for discovery/registry."""
    return {
        "name": "OptBinning",
        "repo": "https://github.com/guillermo-navas-palencia/optbinning",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPTBINNING_AVAILABLE,
        "load_error": _OPTBINNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_optbinning_available",
            "optbinning_memory_add",
            "optbinning_memory_search",
        ],
    }


__all__ = [
    "is_optbinning_available",
    "optbinning_memory_add",
    "optbinning_memory_search",
    "optbinning_get_info",
]

if _OPTBINNING_AVAILABLE:
    _logger.info("OptBinning adapter configured")
else:
    _logger.debug("OptBinning adapter not configured")
