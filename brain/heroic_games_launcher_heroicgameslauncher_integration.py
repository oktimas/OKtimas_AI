"""Heroic-Games-Launcher/HeroicGamesLauncher integration for OKTIMAS.

Heroic-Games-Launcher/HeroicGamesLauncher (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/heroic-games-launcher/heroicgameslauncher

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_URL',)
_HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_ENDPOINT = _val
        break
_HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_AVAILABLE = bool(_HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_ENDPOINT)
_HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_IMPORT_ERROR = None if _HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Heroic-Games-Launcher/HeroicGamesLauncher adapter"
)


_logger = logging.getLogger("oktimas.heroic_games_launcher_heroicgameslauncher")


def is_heroic_games_launcher_heroicgameslauncher_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_AVAILABLE


def heroic_games_launcher_heroicgameslauncher_memory_add(text: str, namespace: str = "heroic_games_launcher_heroicgameslauncher") -> str:
    """Store a note in the OKTIMAS memory layer under the Heroic-Games-Launcher/HeroicGamesLauncher namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def heroic_games_launcher_heroicgameslauncher_memory_search(query: str, namespace: str = "heroic_games_launcher_heroicgameslauncher", k: int = 3) -> list:
    """Search OKTIMAS memory for Heroic-Games-Launcher/HeroicGamesLauncher notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def heroic_games_launcher_heroicgameslauncher_get_info() -> dict:
    """Return Heroic-Games-Launcher/HeroicGamesLauncher integration info for discovery/registry."""
    return {
        "name": "Heroic-Games-Launcher/HeroicGamesLauncher",
        "repo": "https://github.com/heroic-games-launcher/heroicgameslauncher",
        "license": "unverified",
        "kind": "adapter",
        "available": _HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_AVAILABLE,
        "load_error": _HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_heroic_games_launcher_heroicgameslauncher_available",
            "heroic_games_launcher_heroicgameslauncher_memory_add",
            "heroic_games_launcher_heroicgameslauncher_memory_search",
        ],
    }


__all__ = [
    "is_heroic_games_launcher_heroicgameslauncher_available",
    "heroic_games_launcher_heroicgameslauncher_memory_add",
    "heroic_games_launcher_heroicgameslauncher_memory_search",
    "heroic_games_launcher_heroicgameslauncher_get_info",
]

if _HEROIC_GAMES_LAUNCHER_HEROICGAMESLAUNCHER_AVAILABLE:
    _logger.info("Heroic-Games-Launcher/HeroicGamesLauncher adapter configured")
else:
    _logger.debug("Heroic-Games-Launcher/HeroicGamesLauncher adapter not configured")
