"""hermes-webui integration for OKTIMAS.

hermes-webui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nesquena/hermes-webui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HERMES_WEBUI_URL',)
_HERMES_WEBUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HERMES_WEBUI_ENDPOINT = _val
        break
_HERMES_WEBUI_AVAILABLE = bool(_HERMES_WEBUI_ENDPOINT)
_HERMES_WEBUI_IMPORT_ERROR = None if _HERMES_WEBUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hermes-webui adapter"
)


_logger = logging.getLogger("oktimas.hermes_webui")


def is_hermes_webui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HERMES_WEBUI_AVAILABLE


def hermes_webui_memory_add(text: str, namespace: str = "hermes_webui") -> str:
    """Store a note in the OKTIMAS memory layer under the hermes-webui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hermes_webui_memory_search(query: str, namespace: str = "hermes_webui", k: int = 3) -> list:
    """Search OKTIMAS memory for hermes-webui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hermes_webui_get_info() -> dict:
    """Return hermes-webui integration info for discovery/registry."""
    return {
        "name": "hermes-webui",
        "repo": "https://github.com/nesquena/hermes-webui",
        "license": "unverified",
        "kind": "adapter",
        "available": _HERMES_WEBUI_AVAILABLE,
        "load_error": _HERMES_WEBUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hermes_webui_available",
            "hermes_webui_memory_add",
            "hermes_webui_memory_search",
        ],
    }


__all__ = [
    "is_hermes_webui_available",
    "hermes_webui_memory_add",
    "hermes_webui_memory_search",
    "hermes_webui_get_info",
]

if _HERMES_WEBUI_AVAILABLE:
    _logger.info("hermes-webui adapter configured")
else:
    _logger.debug("hermes-webui adapter not configured")
