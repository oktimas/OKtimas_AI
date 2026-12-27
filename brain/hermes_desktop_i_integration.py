"""hermes-desktop integration for OKTIMAS.

hermes-desktop (MIT) [74] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fathah/hermes-desktop

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HERMES_DESKTOP_I_URL',)
_HERMES_DESKTOP_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HERMES_DESKTOP_I_ENDPOINT = _val
        break
_HERMES_DESKTOP_I_AVAILABLE = bool(_HERMES_DESKTOP_I_ENDPOINT)
_HERMES_DESKTOP_I_IMPORT_ERROR = None if _HERMES_DESKTOP_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hermes-desktop adapter"
)


_logger = logging.getLogger("oktimas.hermes_desktop_i")


def is_hermes_desktop_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HERMES_DESKTOP_I_AVAILABLE


def hermes_desktop_i_memory_add(text: str, namespace: str = "hermes_desktop_i") -> str:
    """Store a note in the OKTIMAS memory layer under the hermes-desktop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hermes_desktop_i_memory_search(query: str, namespace: str = "hermes_desktop_i", k: int = 3) -> list:
    """Search OKTIMAS memory for hermes-desktop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hermes_desktop_i_get_info() -> dict:
    """Return hermes-desktop integration info for discovery/registry."""
    return {
        "name": "hermes-desktop",
        "repo": "https://github.com/fathah/hermes-desktop",
        "license": "MIT",
        "kind": "adapter",
        "available": _HERMES_DESKTOP_I_AVAILABLE,
        "load_error": _HERMES_DESKTOP_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hermes_desktop_i_available",
            "hermes_desktop_i_memory_add",
            "hermes_desktop_i_memory_search",
        ],
    }


__all__ = [
    "is_hermes_desktop_i_available",
    "hermes_desktop_i_memory_add",
    "hermes_desktop_i_memory_search",
    "hermes_desktop_i_get_info",
]

if _HERMES_DESKTOP_I_AVAILABLE:
    _logger.info("hermes-desktop adapter configured")
else:
    _logger.debug("hermes-desktop adapter not configured")
