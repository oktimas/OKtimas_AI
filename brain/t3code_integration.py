"""t3code integration for OKTIMAS.

t3code (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pingdotgg/t3code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('T3CODE_URL',)
_T3CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _T3CODE_ENDPOINT = _val
        break
_T3CODE_AVAILABLE = bool(_T3CODE_ENDPOINT)
_T3CODE_IMPORT_ERROR = None if _T3CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the t3code adapter"
)


_logger = logging.getLogger("oktimas.t3code")


def is_t3code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _T3CODE_AVAILABLE


def t3code_memory_add(text: str, namespace: str = "t3code") -> str:
    """Store a note in the OKTIMAS memory layer under the t3code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def t3code_memory_search(query: str, namespace: str = "t3code", k: int = 3) -> list:
    """Search OKTIMAS memory for t3code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def t3code_get_info() -> dict:
    """Return t3code integration info for discovery/registry."""
    return {
        "name": "t3code",
        "repo": "https://github.com/pingdotgg/t3code",
        "license": "unverified",
        "kind": "adapter",
        "available": _T3CODE_AVAILABLE,
        "load_error": _T3CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_t3code_available",
            "t3code_memory_add",
            "t3code_memory_search",
        ],
    }


__all__ = [
    "is_t3code_available",
    "t3code_memory_add",
    "t3code_memory_search",
    "t3code_get_info",
]

if _T3CODE_AVAILABLE:
    _logger.info("t3code adapter configured")
else:
    _logger.debug("t3code adapter not configured")
