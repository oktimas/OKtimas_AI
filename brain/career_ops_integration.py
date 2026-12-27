"""career-ops integration for OKTIMAS.

career-ops (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/career-ops-hq/career-ops

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAREER_OPS_URL',)
_CAREER_OPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAREER_OPS_ENDPOINT = _val
        break
_CAREER_OPS_AVAILABLE = bool(_CAREER_OPS_ENDPOINT)
_CAREER_OPS_IMPORT_ERROR = None if _CAREER_OPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the career-ops adapter"
)


_logger = logging.getLogger("oktimas.career_ops")


def is_career_ops_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAREER_OPS_AVAILABLE


def career_ops_memory_add(text: str, namespace: str = "career_ops") -> str:
    """Store a note in the OKTIMAS memory layer under the career-ops namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def career_ops_memory_search(query: str, namespace: str = "career_ops", k: int = 3) -> list:
    """Search OKTIMAS memory for career-ops notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def career_ops_get_info() -> dict:
    """Return career-ops integration info for discovery/registry."""
    return {
        "name": "career-ops",
        "repo": "https://github.com/career-ops-hq/career-ops",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAREER_OPS_AVAILABLE,
        "load_error": _CAREER_OPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_career_ops_available",
            "career_ops_memory_add",
            "career_ops_memory_search",
        ],
    }


__all__ = [
    "is_career_ops_available",
    "career_ops_memory_add",
    "career_ops_memory_search",
    "career_ops_get_info",
]

if _CAREER_OPS_AVAILABLE:
    _logger.info("career-ops adapter configured")
else:
    _logger.debug("career-ops adapter not configured")
