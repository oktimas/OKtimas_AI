"""OrcaReplay integration for OKTIMAS.

OrcaReplay (Apache-2.0) [59] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Continuum-AI-Corp/OrcaReplay

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORCAREPLAY_I_URL',)
_ORCAREPLAY_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORCAREPLAY_I_ENDPOINT = _val
        break
_ORCAREPLAY_I_AVAILABLE = bool(_ORCAREPLAY_I_ENDPOINT)
_ORCAREPLAY_I_IMPORT_ERROR = None if _ORCAREPLAY_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OrcaReplay adapter"
)


_logger = logging.getLogger("oktimas.orcareplay_i")


def is_orcareplay_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORCAREPLAY_I_AVAILABLE


def orcareplay_i_memory_add(text: str, namespace: str = "orcareplay_i") -> str:
    """Store a note in the OKTIMAS memory layer under the OrcaReplay namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orcareplay_i_memory_search(query: str, namespace: str = "orcareplay_i", k: int = 3) -> list:
    """Search OKTIMAS memory for OrcaReplay notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orcareplay_i_get_info() -> dict:
    """Return OrcaReplay integration info for discovery/registry."""
    return {
        "name": "OrcaReplay",
        "repo": "https://github.com/Continuum-AI-Corp/OrcaReplay",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ORCAREPLAY_I_AVAILABLE,
        "load_error": _ORCAREPLAY_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orcareplay_i_available",
            "orcareplay_i_memory_add",
            "orcareplay_i_memory_search",
        ],
    }


__all__ = [
    "is_orcareplay_i_available",
    "orcareplay_i_memory_add",
    "orcareplay_i_memory_search",
    "orcareplay_i_get_info",
]

if _ORCAREPLAY_I_AVAILABLE:
    _logger.info("OrcaReplay adapter configured")
else:
    _logger.debug("OrcaReplay adapter not configured")
