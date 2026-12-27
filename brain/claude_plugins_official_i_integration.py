"""claude-plugins-official integration for OKTIMAS.

claude-plugins-official (Apache-2.0) [26] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/claude-plugins-official

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_PLUGINS_OFFICIAL_I_URL',)
_CLAUDE_PLUGINS_OFFICIAL_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_PLUGINS_OFFICIAL_I_ENDPOINT = _val
        break
_CLAUDE_PLUGINS_OFFICIAL_I_AVAILABLE = bool(_CLAUDE_PLUGINS_OFFICIAL_I_ENDPOINT)
_CLAUDE_PLUGINS_OFFICIAL_I_IMPORT_ERROR = None if _CLAUDE_PLUGINS_OFFICIAL_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-plugins-official adapter"
)


_logger = logging.getLogger("oktimas.claude_plugins_official_i")


def is_claude_plugins_official_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_PLUGINS_OFFICIAL_I_AVAILABLE


def claude_plugins_official_i_memory_add(text: str, namespace: str = "claude_plugins_official_i") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-plugins-official namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_plugins_official_i_memory_search(query: str, namespace: str = "claude_plugins_official_i", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-plugins-official notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_plugins_official_i_get_info() -> dict:
    """Return claude-plugins-official integration info for discovery/registry."""
    return {
        "name": "claude-plugins-official",
        "repo": "https://github.com/anthropics/claude-plugins-official",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CLAUDE_PLUGINS_OFFICIAL_I_AVAILABLE,
        "load_error": _CLAUDE_PLUGINS_OFFICIAL_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_plugins_official_i_available",
            "claude_plugins_official_i_memory_add",
            "claude_plugins_official_i_memory_search",
        ],
    }


__all__ = [
    "is_claude_plugins_official_i_available",
    "claude_plugins_official_i_memory_add",
    "claude_plugins_official_i_memory_search",
    "claude_plugins_official_i_get_info",
]

if _CLAUDE_PLUGINS_OFFICIAL_I_AVAILABLE:
    _logger.info("claude-plugins-official adapter configured")
else:
    _logger.debug("claude-plugins-official adapter not configured")
