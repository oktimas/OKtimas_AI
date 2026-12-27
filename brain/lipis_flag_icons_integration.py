"""lipis/flag-icons integration for OKTIMAS.

lipis/flag-icons (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lipis/flag-icons

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIPIS_FLAG_ICONS_URL',)
_LIPIS_FLAG_ICONS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIPIS_FLAG_ICONS_ENDPOINT = _val
        break
_LIPIS_FLAG_ICONS_AVAILABLE = bool(_LIPIS_FLAG_ICONS_ENDPOINT)
_LIPIS_FLAG_ICONS_IMPORT_ERROR = None if _LIPIS_FLAG_ICONS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lipis/flag-icons adapter"
)


_logger = logging.getLogger("oktimas.lipis_flag_icons")


def is_lipis_flag_icons_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIPIS_FLAG_ICONS_AVAILABLE


def lipis_flag_icons_memory_add(text: str, namespace: str = "lipis_flag_icons") -> str:
    """Store a note in the OKTIMAS memory layer under the lipis/flag-icons namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lipis_flag_icons_memory_search(query: str, namespace: str = "lipis_flag_icons", k: int = 3) -> list:
    """Search OKTIMAS memory for lipis/flag-icons notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lipis_flag_icons_get_info() -> dict:
    """Return lipis/flag-icons integration info for discovery/registry."""
    return {
        "name": "lipis/flag-icons",
        "repo": "https://github.com/lipis/flag-icons",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIPIS_FLAG_ICONS_AVAILABLE,
        "load_error": _LIPIS_FLAG_ICONS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lipis_flag_icons_available",
            "lipis_flag_icons_memory_add",
            "lipis_flag_icons_memory_search",
        ],
    }


__all__ = [
    "is_lipis_flag_icons_available",
    "lipis_flag_icons_memory_add",
    "lipis_flag_icons_memory_search",
    "lipis_flag_icons_get_info",
]

if _LIPIS_FLAG_ICONS_AVAILABLE:
    _logger.info("lipis/flag-icons adapter configured")
else:
    _logger.debug("lipis/flag-icons adapter not configured")
