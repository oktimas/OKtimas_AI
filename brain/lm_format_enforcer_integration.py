"""LM Format Enforcer integration for OKTIMAS.

LM Format Enforcer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/noamgat/lm-format-enforcer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LM_FORMAT_ENFORCER_URL',)
_LM_FORMAT_ENFORCER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LM_FORMAT_ENFORCER_ENDPOINT = _val
        break
_LM_FORMAT_ENFORCER_AVAILABLE = bool(_LM_FORMAT_ENFORCER_ENDPOINT)
_LM_FORMAT_ENFORCER_IMPORT_ERROR = None if _LM_FORMAT_ENFORCER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LM Format Enforcer adapter"
)


_logger = logging.getLogger("oktimas.lm_format_enforcer")


def is_lm_format_enforcer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LM_FORMAT_ENFORCER_AVAILABLE


def lm_format_enforcer_memory_add(text: str, namespace: str = "lm_format_enforcer") -> str:
    """Store a note in the OKTIMAS memory layer under the LM Format Enforcer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lm_format_enforcer_memory_search(query: str, namespace: str = "lm_format_enforcer", k: int = 3) -> list:
    """Search OKTIMAS memory for LM Format Enforcer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lm_format_enforcer_get_info() -> dict:
    """Return LM Format Enforcer integration info for discovery/registry."""
    return {
        "name": "LM Format Enforcer",
        "repo": "https://github.com/noamgat/lm-format-enforcer",
        "license": "unverified",
        "kind": "adapter",
        "available": _LM_FORMAT_ENFORCER_AVAILABLE,
        "load_error": _LM_FORMAT_ENFORCER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lm_format_enforcer_available",
            "lm_format_enforcer_memory_add",
            "lm_format_enforcer_memory_search",
        ],
    }


__all__ = [
    "is_lm_format_enforcer_available",
    "lm_format_enforcer_memory_add",
    "lm_format_enforcer_memory_search",
    "lm_format_enforcer_get_info",
]

if _LM_FORMAT_ENFORCER_AVAILABLE:
    _logger.info("LM Format Enforcer adapter configured")
else:
    _logger.debug("LM Format Enforcer adapter not configured")
