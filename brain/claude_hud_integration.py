"""claude-hud integration for OKTIMAS.

claude-hud (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jarrodwatts/claude-hud

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_HUD_URL',)
_CLAUDE_HUD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_HUD_ENDPOINT = _val
        break
_CLAUDE_HUD_AVAILABLE = bool(_CLAUDE_HUD_ENDPOINT)
_CLAUDE_HUD_IMPORT_ERROR = None if _CLAUDE_HUD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-hud adapter"
)


_logger = logging.getLogger("oktimas.claude_hud")


def is_claude_hud_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_HUD_AVAILABLE


def claude_hud_memory_add(text: str, namespace: str = "claude_hud") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-hud namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_hud_memory_search(query: str, namespace: str = "claude_hud", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-hud notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_hud_get_info() -> dict:
    """Return claude-hud integration info for discovery/registry."""
    return {
        "name": "claude-hud",
        "repo": "https://github.com/jarrodwatts/claude-hud",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_HUD_AVAILABLE,
        "load_error": _CLAUDE_HUD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_hud_available",
            "claude_hud_memory_add",
            "claude_hud_memory_search",
        ],
    }


__all__ = [
    "is_claude_hud_available",
    "claude_hud_memory_add",
    "claude_hud_memory_search",
    "claude_hud_get_info",
]

if _CLAUDE_HUD_AVAILABLE:
    _logger.info("claude-hud adapter configured")
else:
    _logger.debug("claude-hud adapter not configured")
