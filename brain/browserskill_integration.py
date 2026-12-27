"""BrowserSkill integration for OKTIMAS.

BrowserSkill (MIT) [34] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Tencent/BrowserSkill

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSERSKILL_URL',)
_BROWSERSKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSERSKILL_ENDPOINT = _val
        break
_BROWSERSKILL_AVAILABLE = bool(_BROWSERSKILL_ENDPOINT)
_BROWSERSKILL_IMPORT_ERROR = None if _BROWSERSKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BrowserSkill adapter"
)


_logger = logging.getLogger("oktimas.browserskill")


def is_browserskill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSERSKILL_AVAILABLE


def browserskill_memory_add(text: str, namespace: str = "browserskill") -> str:
    """Store a note in the OKTIMAS memory layer under the BrowserSkill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browserskill_memory_search(query: str, namespace: str = "browserskill", k: int = 3) -> list:
    """Search OKTIMAS memory for BrowserSkill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browserskill_get_info() -> dict:
    """Return BrowserSkill integration info for discovery/registry."""
    return {
        "name": "BrowserSkill",
        "repo": "https://github.com/Tencent/BrowserSkill",
        "license": "MIT",
        "kind": "adapter",
        "available": _BROWSERSKILL_AVAILABLE,
        "load_error": _BROWSERSKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browserskill_available",
            "browserskill_memory_add",
            "browserskill_memory_search",
        ],
    }


__all__ = [
    "is_browserskill_available",
    "browserskill_memory_add",
    "browserskill_memory_search",
    "browserskill_get_info",
]

if _BROWSERSKILL_AVAILABLE:
    _logger.info("BrowserSkill adapter configured")
else:
    _logger.debug("BrowserSkill adapter not configured")
