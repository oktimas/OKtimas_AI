"""hermes-workspace integration for OKTIMAS.

hermes-workspace (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/outsourc-e/hermes-workspace

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HERMES_WORKSPACE_URL',)
_HERMES_WORKSPACE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HERMES_WORKSPACE_ENDPOINT = _val
        break
_HERMES_WORKSPACE_AVAILABLE = bool(_HERMES_WORKSPACE_ENDPOINT)
_HERMES_WORKSPACE_IMPORT_ERROR = None if _HERMES_WORKSPACE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hermes-workspace adapter"
)


_logger = logging.getLogger("oktimas.hermes_workspace")


def is_hermes_workspace_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HERMES_WORKSPACE_AVAILABLE


def hermes_workspace_memory_add(text: str, namespace: str = "hermes_workspace") -> str:
    """Store a note in the OKTIMAS memory layer under the hermes-workspace namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hermes_workspace_memory_search(query: str, namespace: str = "hermes_workspace", k: int = 3) -> list:
    """Search OKTIMAS memory for hermes-workspace notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hermes_workspace_get_info() -> dict:
    """Return hermes-workspace integration info for discovery/registry."""
    return {
        "name": "hermes-workspace",
        "repo": "https://github.com/outsourc-e/hermes-workspace",
        "license": "unverified",
        "kind": "adapter",
        "available": _HERMES_WORKSPACE_AVAILABLE,
        "load_error": _HERMES_WORKSPACE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hermes_workspace_available",
            "hermes_workspace_memory_add",
            "hermes_workspace_memory_search",
        ],
    }


__all__ = [
    "is_hermes_workspace_available",
    "hermes_workspace_memory_add",
    "hermes_workspace_memory_search",
    "hermes_workspace_get_info",
]

if _HERMES_WORKSPACE_AVAILABLE:
    _logger.info("hermes-workspace adapter configured")
else:
    _logger.debug("hermes-workspace adapter not configured")
