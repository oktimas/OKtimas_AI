"""marimo integration for OKTIMAS.

marimo (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/marimo-team/marimo

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MARIMO_TEAM_MARIMO_URL',)
_MARIMO_TEAM_MARIMO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARIMO_TEAM_MARIMO_ENDPOINT = _val
        break
_MARIMO_TEAM_MARIMO_AVAILABLE = bool(_MARIMO_TEAM_MARIMO_ENDPOINT)
_MARIMO_TEAM_MARIMO_IMPORT_ERROR = None if _MARIMO_TEAM_MARIMO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the marimo adapter"
)


_logger = logging.getLogger("oktimas.marimo_team_marimo")


def is_marimo_team_marimo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARIMO_TEAM_MARIMO_AVAILABLE


def marimo_team_marimo_memory_add(text: str, namespace: str = "marimo_team_marimo") -> str:
    """Store a note in the OKTIMAS memory layer under the marimo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marimo_team_marimo_memory_search(query: str, namespace: str = "marimo_team_marimo", k: int = 3) -> list:
    """Search OKTIMAS memory for marimo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marimo_team_marimo_get_info() -> dict:
    """Return marimo integration info for discovery/registry."""
    return {
        "name": "marimo",
        "repo": "https://github.com/marimo-team/marimo",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _MARIMO_TEAM_MARIMO_AVAILABLE,
        "load_error": _MARIMO_TEAM_MARIMO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marimo_team_marimo_available",
            "marimo_team_marimo_memory_add",
            "marimo_team_marimo_memory_search",
        ],
    }


__all__ = [
    "is_marimo_team_marimo_available",
    "marimo_team_marimo_memory_add",
    "marimo_team_marimo_memory_search",
    "marimo_team_marimo_get_info",
]

if _MARIMO_TEAM_MARIMO_AVAILABLE:
    _logger.info("marimo adapter configured")
else:
    _logger.debug("marimo adapter not configured")
