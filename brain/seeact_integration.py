"""SeeAct integration for OKTIMAS.

SeeAct (MIT) [B203] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OSU-NLP-Group/SeeAct

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEEACT_DIR',)
_SEEACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEEACT_ENDPOINT = _val
        break
_SEEACT_AVAILABLE = bool(_SEEACT_ENDPOINT)
_SEEACT_IMPORT_ERROR = None if _SEEACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SeeAct adapter"
)


_logger = logging.getLogger("oktimas.seeact")


def is_seeact_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEEACT_AVAILABLE


def seeact_memory_add(text: str, namespace: str = "seeact") -> str:
    """Store a note in the OKTIMAS memory layer under the SeeAct namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def seeact_memory_search(query: str, namespace: str = "seeact", k: int = 3) -> list:
    """Search OKTIMAS memory for SeeAct notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def seeact_get_info() -> dict:
    """Return SeeAct integration info for discovery/registry."""
    return {
        "name": "SeeAct",
        "repo": "https://github.com/OSU-NLP-Group/SeeAct",
        "license": "MIT",
        "kind": "adapter",
        "available": _SEEACT_AVAILABLE,
        "load_error": _SEEACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_seeact_available",
            "seeact_memory_add",
            "seeact_memory_search",
        ],
    }


__all__ = [
    "is_seeact_available",
    "seeact_memory_add",
    "seeact_memory_search",
    "seeact_get_info",
]

if _SEEACT_AVAILABLE:
    _logger.info("SeeAct adapter configured")
else:
    _logger.debug("SeeAct adapter not configured")
