"""mattermost/focalboard integration for OKTIMAS.

mattermost/focalboard (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mattermost/focalboard

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MATTERMOST_FOCALBOARD_URL',)
_MATTERMOST_FOCALBOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MATTERMOST_FOCALBOARD_ENDPOINT = _val
        break
_MATTERMOST_FOCALBOARD_AVAILABLE = bool(_MATTERMOST_FOCALBOARD_ENDPOINT)
_MATTERMOST_FOCALBOARD_IMPORT_ERROR = None if _MATTERMOST_FOCALBOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mattermost/focalboard adapter"
)


_logger = logging.getLogger("oktimas.mattermost_focalboard")


def is_mattermost_focalboard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MATTERMOST_FOCALBOARD_AVAILABLE


def mattermost_focalboard_memory_add(text: str, namespace: str = "mattermost_focalboard") -> str:
    """Store a note in the OKTIMAS memory layer under the mattermost/focalboard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mattermost_focalboard_memory_search(query: str, namespace: str = "mattermost_focalboard", k: int = 3) -> list:
    """Search OKTIMAS memory for mattermost/focalboard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mattermost_focalboard_get_info() -> dict:
    """Return mattermost/focalboard integration info for discovery/registry."""
    return {
        "name": "mattermost/focalboard",
        "repo": "https://github.com/mattermost/focalboard",
        "license": "unverified",
        "kind": "adapter",
        "available": _MATTERMOST_FOCALBOARD_AVAILABLE,
        "load_error": _MATTERMOST_FOCALBOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mattermost_focalboard_available",
            "mattermost_focalboard_memory_add",
            "mattermost_focalboard_memory_search",
        ],
    }


__all__ = [
    "is_mattermost_focalboard_available",
    "mattermost_focalboard_memory_add",
    "mattermost_focalboard_memory_search",
    "mattermost_focalboard_get_info",
]

if _MATTERMOST_FOCALBOARD_AVAILABLE:
    _logger.info("mattermost/focalboard adapter configured")
else:
    _logger.debug("mattermost/focalboard adapter not configured")
