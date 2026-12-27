"""sgenoud/replicad integration for OKTIMAS.

sgenoud/replicad (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sgenoud/replicad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SGENOUD_REPLICAD_URL',)
_SGENOUD_REPLICAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SGENOUD_REPLICAD_ENDPOINT = _val
        break
_SGENOUD_REPLICAD_AVAILABLE = bool(_SGENOUD_REPLICAD_ENDPOINT)
_SGENOUD_REPLICAD_IMPORT_ERROR = None if _SGENOUD_REPLICAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sgenoud/replicad adapter"
)


_logger = logging.getLogger("oktimas.sgenoud_replicad")


def is_sgenoud_replicad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SGENOUD_REPLICAD_AVAILABLE


def sgenoud_replicad_memory_add(text: str, namespace: str = "sgenoud_replicad") -> str:
    """Store a note in the OKTIMAS memory layer under the sgenoud/replicad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sgenoud_replicad_memory_search(query: str, namespace: str = "sgenoud_replicad", k: int = 3) -> list:
    """Search OKTIMAS memory for sgenoud/replicad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sgenoud_replicad_get_info() -> dict:
    """Return sgenoud/replicad integration info for discovery/registry."""
    return {
        "name": "sgenoud/replicad",
        "repo": "https://github.com/sgenoud/replicad",
        "license": "unverified",
        "kind": "adapter",
        "available": _SGENOUD_REPLICAD_AVAILABLE,
        "load_error": _SGENOUD_REPLICAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sgenoud_replicad_available",
            "sgenoud_replicad_memory_add",
            "sgenoud_replicad_memory_search",
        ],
    }


__all__ = [
    "is_sgenoud_replicad_available",
    "sgenoud_replicad_memory_add",
    "sgenoud_replicad_memory_search",
    "sgenoud_replicad_get_info",
]

if _SGENOUD_REPLICAD_AVAILABLE:
    _logger.info("sgenoud/replicad adapter configured")
else:
    _logger.debug("sgenoud/replicad adapter not configured")
