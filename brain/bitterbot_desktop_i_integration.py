"""bitterbot-desktop integration for OKTIMAS.

bitterbot-desktop (MIT) [22] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Bitterbot-AI/bitterbot-desktop

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BITTERBOT_DESKTOP_I_URL',)
_BITTERBOT_DESKTOP_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BITTERBOT_DESKTOP_I_ENDPOINT = _val
        break
_BITTERBOT_DESKTOP_I_AVAILABLE = bool(_BITTERBOT_DESKTOP_I_ENDPOINT)
_BITTERBOT_DESKTOP_I_IMPORT_ERROR = None if _BITTERBOT_DESKTOP_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bitterbot-desktop adapter"
)


_logger = logging.getLogger("oktimas.bitterbot_desktop_i")


def is_bitterbot_desktop_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BITTERBOT_DESKTOP_I_AVAILABLE


def bitterbot_desktop_i_memory_add(text: str, namespace: str = "bitterbot_desktop_i") -> str:
    """Store a note in the OKTIMAS memory layer under the bitterbot-desktop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bitterbot_desktop_i_memory_search(query: str, namespace: str = "bitterbot_desktop_i", k: int = 3) -> list:
    """Search OKTIMAS memory for bitterbot-desktop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bitterbot_desktop_i_get_info() -> dict:
    """Return bitterbot-desktop integration info for discovery/registry."""
    return {
        "name": "bitterbot-desktop",
        "repo": "https://github.com/Bitterbot-AI/bitterbot-desktop",
        "license": "MIT",
        "kind": "adapter",
        "available": _BITTERBOT_DESKTOP_I_AVAILABLE,
        "load_error": _BITTERBOT_DESKTOP_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bitterbot_desktop_i_available",
            "bitterbot_desktop_i_memory_add",
            "bitterbot_desktop_i_memory_search",
        ],
    }


__all__ = [
    "is_bitterbot_desktop_i_available",
    "bitterbot_desktop_i_memory_add",
    "bitterbot_desktop_i_memory_search",
    "bitterbot_desktop_i_get_info",
]

if _BITTERBOT_DESKTOP_I_AVAILABLE:
    _logger.info("bitterbot-desktop adapter configured")
else:
    _logger.debug("bitterbot-desktop adapter not configured")
