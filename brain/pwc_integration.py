"""pwc integration for OKTIMAS.

pwc (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zziz/pwc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PWC_URL',)
_PWC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PWC_ENDPOINT = _val
        break
_PWC_AVAILABLE = bool(_PWC_ENDPOINT)
_PWC_IMPORT_ERROR = None if _PWC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pwc adapter"
)


_logger = logging.getLogger("oktimas.pwc")


def is_pwc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PWC_AVAILABLE


def pwc_memory_add(text: str, namespace: str = "pwc") -> str:
    """Store a note in the OKTIMAS memory layer under the pwc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pwc_memory_search(query: str, namespace: str = "pwc", k: int = 3) -> list:
    """Search OKTIMAS memory for pwc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pwc_get_info() -> dict:
    """Return pwc integration info for discovery/registry."""
    return {
        "name": "pwc",
        "repo": "https://github.com/zziz/pwc",
        "license": "unverified",
        "kind": "adapter",
        "available": _PWC_AVAILABLE,
        "load_error": _PWC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pwc_available",
            "pwc_memory_add",
            "pwc_memory_search",
        ],
    }


__all__ = [
    "is_pwc_available",
    "pwc_memory_add",
    "pwc_memory_search",
    "pwc_get_info",
]

if _PWC_AVAILABLE:
    _logger.info("pwc adapter configured")
else:
    _logger.debug("pwc adapter not configured")
