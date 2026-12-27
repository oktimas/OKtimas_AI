"""Janus integration for OKTIMAS.

Janus (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/janus-sh/janus

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JANUS_SH_JANUS_URL',)
_JANUS_SH_JANUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JANUS_SH_JANUS_ENDPOINT = _val
        break
_JANUS_SH_JANUS_AVAILABLE = bool(_JANUS_SH_JANUS_ENDPOINT)
_JANUS_SH_JANUS_IMPORT_ERROR = None if _JANUS_SH_JANUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Janus adapter"
)


_logger = logging.getLogger("oktimas.janus_sh_janus")


def is_janus_sh_janus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JANUS_SH_JANUS_AVAILABLE


def janus_sh_janus_memory_add(text: str, namespace: str = "janus_sh_janus") -> str:
    """Store a note in the OKTIMAS memory layer under the Janus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def janus_sh_janus_memory_search(query: str, namespace: str = "janus_sh_janus", k: int = 3) -> list:
    """Search OKTIMAS memory for Janus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def janus_sh_janus_get_info() -> dict:
    """Return Janus integration info for discovery/registry."""
    return {
        "name": "Janus",
        "repo": "https://github.com/janus-sh/janus",
        "license": "MIT",
        "kind": "adapter",
        "available": _JANUS_SH_JANUS_AVAILABLE,
        "load_error": _JANUS_SH_JANUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_janus_sh_janus_available",
            "janus_sh_janus_memory_add",
            "janus_sh_janus_memory_search",
        ],
    }


__all__ = [
    "is_janus_sh_janus_available",
    "janus_sh_janus_memory_add",
    "janus_sh_janus_memory_search",
    "janus_sh_janus_get_info",
]

if _JANUS_SH_JANUS_AVAILABLE:
    _logger.info("Janus adapter configured")
else:
    _logger.debug("Janus adapter not configured")
