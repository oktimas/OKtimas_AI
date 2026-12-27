"""OpenBot integration for OKTIMAS.

OpenBot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CopilotKit/OpenBot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COPILOTKIT_OPENBOT_URL',)
_COPILOTKIT_OPENBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COPILOTKIT_OPENBOT_ENDPOINT = _val
        break
_COPILOTKIT_OPENBOT_AVAILABLE = bool(_COPILOTKIT_OPENBOT_ENDPOINT)
_COPILOTKIT_OPENBOT_IMPORT_ERROR = None if _COPILOTKIT_OPENBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenBot adapter"
)


_logger = logging.getLogger("oktimas.copilotkit_openbot")


def is_copilotkit_openbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COPILOTKIT_OPENBOT_AVAILABLE


def copilotkit_openbot_memory_add(text: str, namespace: str = "copilotkit_openbot") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def copilotkit_openbot_memory_search(query: str, namespace: str = "copilotkit_openbot", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def copilotkit_openbot_get_info() -> dict:
    """Return OpenBot integration info for discovery/registry."""
    return {
        "name": "OpenBot",
        "repo": "https://github.com/CopilotKit/OpenBot",
        "license": "unverified",
        "kind": "adapter",
        "available": _COPILOTKIT_OPENBOT_AVAILABLE,
        "load_error": _COPILOTKIT_OPENBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_copilotkit_openbot_available",
            "copilotkit_openbot_memory_add",
            "copilotkit_openbot_memory_search",
        ],
    }


__all__ = [
    "is_copilotkit_openbot_available",
    "copilotkit_openbot_memory_add",
    "copilotkit_openbot_memory_search",
    "copilotkit_openbot_get_info",
]

if _COPILOTKIT_OPENBOT_AVAILABLE:
    _logger.info("OpenBot adapter configured")
else:
    _logger.debug("OpenBot adapter not configured")
