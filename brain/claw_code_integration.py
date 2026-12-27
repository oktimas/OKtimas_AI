"""claw-code integration for OKTIMAS.

claw-code (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ultraworkers/claw-code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAW_CODE_URL',)
_CLAW_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAW_CODE_ENDPOINT = _val
        break
_CLAW_CODE_AVAILABLE = bool(_CLAW_CODE_ENDPOINT)
_CLAW_CODE_IMPORT_ERROR = None if _CLAW_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claw-code adapter"
)


_logger = logging.getLogger("oktimas.claw_code")


def is_claw_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAW_CODE_AVAILABLE


def claw_code_memory_add(text: str, namespace: str = "claw_code") -> str:
    """Store a note in the OKTIMAS memory layer under the claw-code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claw_code_memory_search(query: str, namespace: str = "claw_code", k: int = 3) -> list:
    """Search OKTIMAS memory for claw-code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claw_code_get_info() -> dict:
    """Return claw-code integration info for discovery/registry."""
    return {
        "name": "claw-code",
        "repo": "https://github.com/ultraworkers/claw-code",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAW_CODE_AVAILABLE,
        "load_error": _CLAW_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claw_code_available",
            "claw_code_memory_add",
            "claw_code_memory_search",
        ],
    }


__all__ = [
    "is_claw_code_available",
    "claw_code_memory_add",
    "claw_code_memory_search",
    "claw_code_get_info",
]

if _CLAW_CODE_AVAILABLE:
    _logger.info("claw-code adapter configured")
else:
    _logger.debug("claw-code adapter not configured")
