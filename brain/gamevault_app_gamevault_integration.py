"""gamevault-app/GameVault integration for OKTIMAS.

gamevault-app/GameVault (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gamevault-app/GameVault

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GAMEVAULT_APP_GAMEVAULT_URL',)
_GAMEVAULT_APP_GAMEVAULT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GAMEVAULT_APP_GAMEVAULT_ENDPOINT = _val
        break
_GAMEVAULT_APP_GAMEVAULT_AVAILABLE = bool(_GAMEVAULT_APP_GAMEVAULT_ENDPOINT)
_GAMEVAULT_APP_GAMEVAULT_IMPORT_ERROR = None if _GAMEVAULT_APP_GAMEVAULT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gamevault-app/GameVault adapter"
)


_logger = logging.getLogger("oktimas.gamevault_app_gamevault")


def is_gamevault_app_gamevault_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GAMEVAULT_APP_GAMEVAULT_AVAILABLE


def gamevault_app_gamevault_memory_add(text: str, namespace: str = "gamevault_app_gamevault") -> str:
    """Store a note in the OKTIMAS memory layer under the gamevault-app/GameVault namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gamevault_app_gamevault_memory_search(query: str, namespace: str = "gamevault_app_gamevault", k: int = 3) -> list:
    """Search OKTIMAS memory for gamevault-app/GameVault notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gamevault_app_gamevault_get_info() -> dict:
    """Return gamevault-app/GameVault integration info for discovery/registry."""
    return {
        "name": "gamevault-app/GameVault",
        "repo": "https://github.com/gamevault-app/GameVault",
        "license": "unverified",
        "kind": "adapter",
        "available": _GAMEVAULT_APP_GAMEVAULT_AVAILABLE,
        "load_error": _GAMEVAULT_APP_GAMEVAULT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gamevault_app_gamevault_available",
            "gamevault_app_gamevault_memory_add",
            "gamevault_app_gamevault_memory_search",
        ],
    }


__all__ = [
    "is_gamevault_app_gamevault_available",
    "gamevault_app_gamevault_memory_add",
    "gamevault_app_gamevault_memory_search",
    "gamevault_app_gamevault_get_info",
]

if _GAMEVAULT_APP_GAMEVAULT_AVAILABLE:
    _logger.info("gamevault-app/GameVault adapter configured")
else:
    _logger.debug("gamevault-app/GameVault adapter not configured")
