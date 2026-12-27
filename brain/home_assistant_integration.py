"""Home Assistant integration for OKTIMAS.

Home Assistant (Apache-2.0) [313] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/home-assistant/core

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HASS_BASE_URL',)
_HOME_ASSISTANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOME_ASSISTANT_ENDPOINT = _val
        break
_HOME_ASSISTANT_AVAILABLE = bool(_HOME_ASSISTANT_ENDPOINT)
_HOME_ASSISTANT_IMPORT_ERROR = None if _HOME_ASSISTANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Home Assistant adapter"
)


_logger = logging.getLogger("oktimas.home_assistant")


def is_home_assistant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOME_ASSISTANT_AVAILABLE


def home_assistant_memory_add(text: str, namespace: str = "home_assistant") -> str:
    """Store a note in the OKTIMAS memory layer under the Home Assistant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def home_assistant_memory_search(query: str, namespace: str = "home_assistant", k: int = 3) -> list:
    """Search OKTIMAS memory for Home Assistant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def home_assistant_get_info() -> dict:
    """Return Home Assistant integration info for discovery/registry."""
    return {
        "name": "Home Assistant",
        "repo": "https://github.com/home-assistant/core",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HOME_ASSISTANT_AVAILABLE,
        "load_error": _HOME_ASSISTANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_home_assistant_available",
            "home_assistant_memory_add",
            "home_assistant_memory_search",
        ],
    }


__all__ = [
    "is_home_assistant_available",
    "home_assistant_memory_add",
    "home_assistant_memory_search",
    "home_assistant_get_info",
]

if _HOME_ASSISTANT_AVAILABLE:
    _logger.info("Home Assistant adapter configured")
else:
    _logger.debug("Home Assistant adapter not configured")
