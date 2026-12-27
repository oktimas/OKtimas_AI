"""awesome-ai-plugins integration for OKTIMAS.

awesome-ai-plugins (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashgraph-online/awesome-ai-plugins

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_AI_PLUGINS_URL',)
_AWESOME_AI_PLUGINS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_AI_PLUGINS_ENDPOINT = _val
        break
_AWESOME_AI_PLUGINS_AVAILABLE = bool(_AWESOME_AI_PLUGINS_ENDPOINT)
_AWESOME_AI_PLUGINS_IMPORT_ERROR = None if _AWESOME_AI_PLUGINS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-ai-plugins adapter"
)


_logger = logging.getLogger("oktimas.awesome_ai_plugins")


def is_awesome_ai_plugins_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_AI_PLUGINS_AVAILABLE


def awesome_ai_plugins_memory_add(text: str, namespace: str = "awesome_ai_plugins") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-ai-plugins namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_ai_plugins_memory_search(query: str, namespace: str = "awesome_ai_plugins", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-ai-plugins notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_ai_plugins_get_info() -> dict:
    """Return awesome-ai-plugins integration info for discovery/registry."""
    return {
        "name": "awesome-ai-plugins",
        "repo": "https://github.com/hashgraph-online/awesome-ai-plugins",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_AI_PLUGINS_AVAILABLE,
        "load_error": _AWESOME_AI_PLUGINS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_ai_plugins_available",
            "awesome_ai_plugins_memory_add",
            "awesome_ai_plugins_memory_search",
        ],
    }


__all__ = [
    "is_awesome_ai_plugins_available",
    "awesome_ai_plugins_memory_add",
    "awesome_ai_plugins_memory_search",
    "awesome_ai_plugins_get_info",
]

if _AWESOME_AI_PLUGINS_AVAILABLE:
    _logger.info("awesome-ai-plugins adapter configured")
else:
    _logger.debug("awesome-ai-plugins adapter not configured")
