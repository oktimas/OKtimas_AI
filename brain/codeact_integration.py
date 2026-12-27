"""CodeAct integration for OKTIMAS.

CodeAct (unverified) [334] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xingyaoww/code-act

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEACT_URL',)
_CODEACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEACT_ENDPOINT = _val
        break
_CODEACT_AVAILABLE = bool(_CODEACT_ENDPOINT)
_CODEACT_IMPORT_ERROR = None if _CODEACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CodeAct adapter"
)


_logger = logging.getLogger("oktimas.codeact")


def is_codeact_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEACT_AVAILABLE


def codeact_memory_add(text: str, namespace: str = "codeact") -> str:
    """Store a note in the OKTIMAS memory layer under the CodeAct namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codeact_memory_search(query: str, namespace: str = "codeact", k: int = 3) -> list:
    """Search OKTIMAS memory for CodeAct notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codeact_get_info() -> dict:
    """Return CodeAct integration info for discovery/registry."""
    return {
        "name": "CodeAct",
        "repo": "https://github.com/xingyaoww/code-act",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODEACT_AVAILABLE,
        "load_error": _CODEACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codeact_available",
            "codeact_memory_add",
            "codeact_memory_search",
        ],
    }


__all__ = [
    "is_codeact_available",
    "codeact_memory_add",
    "codeact_memory_search",
    "codeact_get_info",
]

if _CODEACT_AVAILABLE:
    _logger.info("CodeAct adapter configured")
else:
    _logger.debug("CodeAct adapter not configured")
