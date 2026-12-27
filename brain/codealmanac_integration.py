"""CodeAlmanac integration for OKTIMAS.

CodeAlmanac (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AlmanacCode/codealmanac

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEALMANAC_URL',)
_CODEALMANAC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEALMANAC_ENDPOINT = _val
        break
_CODEALMANAC_AVAILABLE = bool(_CODEALMANAC_ENDPOINT)
_CODEALMANAC_IMPORT_ERROR = None if _CODEALMANAC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CodeAlmanac adapter"
)


_logger = logging.getLogger("oktimas.codealmanac")


def is_codealmanac_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEALMANAC_AVAILABLE


def codealmanac_memory_add(text: str, namespace: str = "codealmanac") -> str:
    """Store a note in the OKTIMAS memory layer under the CodeAlmanac namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codealmanac_memory_search(query: str, namespace: str = "codealmanac", k: int = 3) -> list:
    """Search OKTIMAS memory for CodeAlmanac notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codealmanac_get_info() -> dict:
    """Return CodeAlmanac integration info for discovery/registry."""
    return {
        "name": "CodeAlmanac",
        "repo": "https://github.com/AlmanacCode/codealmanac",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODEALMANAC_AVAILABLE,
        "load_error": _CODEALMANAC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codealmanac_available",
            "codealmanac_memory_add",
            "codealmanac_memory_search",
        ],
    }


__all__ = [
    "is_codealmanac_available",
    "codealmanac_memory_add",
    "codealmanac_memory_search",
    "codealmanac_get_info",
]

if _CODEALMANAC_AVAILABLE:
    _logger.info("CodeAlmanac adapter configured")
else:
    _logger.debug("CodeAlmanac adapter not configured")
