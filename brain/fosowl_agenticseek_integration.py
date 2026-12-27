"""agenticSeek integration for OKTIMAS.

agenticSeek (license GPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fosowl/agenticseek

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FOSOWL_AGENTICSEEK_URL',)
_FOSOWL_AGENTICSEEK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOSOWL_AGENTICSEEK_ENDPOINT = _val
        break
_FOSOWL_AGENTICSEEK_AVAILABLE = bool(_FOSOWL_AGENTICSEEK_ENDPOINT)
_FOSOWL_AGENTICSEEK_IMPORT_ERROR = None if _FOSOWL_AGENTICSEEK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agenticSeek adapter"
)


_logger = logging.getLogger("oktimas.fosowl_agenticseek")


def is_fosowl_agenticseek_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOSOWL_AGENTICSEEK_AVAILABLE


def fosowl_agenticseek_memory_add(text: str, namespace: str = "fosowl_agenticseek") -> str:
    """Store a note in the OKTIMAS memory layer under the agenticSeek namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fosowl_agenticseek_memory_search(query: str, namespace: str = "fosowl_agenticseek", k: int = 3) -> list:
    """Search OKTIMAS memory for agenticSeek notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fosowl_agenticseek_get_info() -> dict:
    """Return agenticSeek integration info for discovery/registry."""
    return {
        "name": "agenticSeek",
        "repo": "https://github.com/fosowl/agenticseek",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _FOSOWL_AGENTICSEEK_AVAILABLE,
        "load_error": _FOSOWL_AGENTICSEEK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fosowl_agenticseek_available",
            "fosowl_agenticseek_memory_add",
            "fosowl_agenticseek_memory_search",
        ],
    }


__all__ = [
    "is_fosowl_agenticseek_available",
    "fosowl_agenticseek_memory_add",
    "fosowl_agenticseek_memory_search",
    "fosowl_agenticseek_get_info",
]

if _FOSOWL_AGENTICSEEK_AVAILABLE:
    _logger.info("agenticSeek adapter configured")
else:
    _logger.debug("agenticSeek adapter not configured")
