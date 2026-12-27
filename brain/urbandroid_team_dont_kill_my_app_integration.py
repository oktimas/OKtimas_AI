"""urbandroid-team/dont-kill-my-app integration for OKTIMAS.

urbandroid-team/dont-kill-my-app (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/urbandroid-team/dont-kill-my-app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('URBANDROID_TEAM_DONT_KILL_MY_APP_URL',)
_URBANDROID_TEAM_DONT_KILL_MY_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _URBANDROID_TEAM_DONT_KILL_MY_APP_ENDPOINT = _val
        break
_URBANDROID_TEAM_DONT_KILL_MY_APP_AVAILABLE = bool(_URBANDROID_TEAM_DONT_KILL_MY_APP_ENDPOINT)
_URBANDROID_TEAM_DONT_KILL_MY_APP_IMPORT_ERROR = None if _URBANDROID_TEAM_DONT_KILL_MY_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the urbandroid-team/dont-kill-my-app adapter"
)


_logger = logging.getLogger("oktimas.urbandroid_team_dont_kill_my_app")


def is_urbandroid_team_dont_kill_my_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _URBANDROID_TEAM_DONT_KILL_MY_APP_AVAILABLE


def urbandroid_team_dont_kill_my_app_memory_add(text: str, namespace: str = "urbandroid_team_dont_kill_my_app") -> str:
    """Store a note in the OKTIMAS memory layer under the urbandroid-team/dont-kill-my-app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def urbandroid_team_dont_kill_my_app_memory_search(query: str, namespace: str = "urbandroid_team_dont_kill_my_app", k: int = 3) -> list:
    """Search OKTIMAS memory for urbandroid-team/dont-kill-my-app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def urbandroid_team_dont_kill_my_app_get_info() -> dict:
    """Return urbandroid-team/dont-kill-my-app integration info for discovery/registry."""
    return {
        "name": "urbandroid-team/dont-kill-my-app",
        "repo": "https://github.com/urbandroid-team/dont-kill-my-app",
        "license": "unverified",
        "kind": "adapter",
        "available": _URBANDROID_TEAM_DONT_KILL_MY_APP_AVAILABLE,
        "load_error": _URBANDROID_TEAM_DONT_KILL_MY_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_urbandroid_team_dont_kill_my_app_available",
            "urbandroid_team_dont_kill_my_app_memory_add",
            "urbandroid_team_dont_kill_my_app_memory_search",
        ],
    }


__all__ = [
    "is_urbandroid_team_dont_kill_my_app_available",
    "urbandroid_team_dont_kill_my_app_memory_add",
    "urbandroid_team_dont_kill_my_app_memory_search",
    "urbandroid_team_dont_kill_my_app_get_info",
]

if _URBANDROID_TEAM_DONT_KILL_MY_APP_AVAILABLE:
    _logger.info("urbandroid-team/dont-kill-my-app adapter configured")
else:
    _logger.debug("urbandroid-team/dont-kill-my-app adapter not configured")
