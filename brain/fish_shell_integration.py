"""fish-shell integration for OKTIMAS.

fish-shell (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fish-shell/fish-shell

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FISH_SHELL_URL',)
_FISH_SHELL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FISH_SHELL_ENDPOINT = _val
        break
_FISH_SHELL_AVAILABLE = bool(_FISH_SHELL_ENDPOINT)
_FISH_SHELL_IMPORT_ERROR = None if _FISH_SHELL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fish-shell adapter"
)


_logger = logging.getLogger("oktimas.fish_shell")


def is_fish_shell_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FISH_SHELL_AVAILABLE


def fish_shell_memory_add(text: str, namespace: str = "fish_shell") -> str:
    """Store a note in the OKTIMAS memory layer under the fish-shell namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fish_shell_memory_search(query: str, namespace: str = "fish_shell", k: int = 3) -> list:
    """Search OKTIMAS memory for fish-shell notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fish_shell_get_info() -> dict:
    """Return fish-shell integration info for discovery/registry."""
    return {
        "name": "fish-shell",
        "repo": "https://github.com/fish-shell/fish-shell",
        "license": "unverified",
        "kind": "adapter",
        "available": _FISH_SHELL_AVAILABLE,
        "load_error": _FISH_SHELL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fish_shell_available",
            "fish_shell_memory_add",
            "fish_shell_memory_search",
        ],
    }


__all__ = [
    "is_fish_shell_available",
    "fish_shell_memory_add",
    "fish_shell_memory_search",
    "fish_shell_get_info",
]

if _FISH_SHELL_AVAILABLE:
    _logger.info("fish-shell adapter configured")
else:
    _logger.debug("fish-shell adapter not configured")
