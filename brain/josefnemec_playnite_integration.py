"""JosefNemec/Playnite integration for OKTIMAS.

JosefNemec/Playnite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JosefNemec/Playnite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JOSEFNEMEC_PLAYNITE_URL',)
_JOSEFNEMEC_PLAYNITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOSEFNEMEC_PLAYNITE_ENDPOINT = _val
        break
_JOSEFNEMEC_PLAYNITE_AVAILABLE = bool(_JOSEFNEMEC_PLAYNITE_ENDPOINT)
_JOSEFNEMEC_PLAYNITE_IMPORT_ERROR = None if _JOSEFNEMEC_PLAYNITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JosefNemec/Playnite adapter"
)


_logger = logging.getLogger("oktimas.josefnemec_playnite")


def is_josefnemec_playnite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOSEFNEMEC_PLAYNITE_AVAILABLE


def josefnemec_playnite_memory_add(text: str, namespace: str = "josefnemec_playnite") -> str:
    """Store a note in the OKTIMAS memory layer under the JosefNemec/Playnite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def josefnemec_playnite_memory_search(query: str, namespace: str = "josefnemec_playnite", k: int = 3) -> list:
    """Search OKTIMAS memory for JosefNemec/Playnite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def josefnemec_playnite_get_info() -> dict:
    """Return JosefNemec/Playnite integration info for discovery/registry."""
    return {
        "name": "JosefNemec/Playnite",
        "repo": "https://github.com/JosefNemec/Playnite",
        "license": "unverified",
        "kind": "adapter",
        "available": _JOSEFNEMEC_PLAYNITE_AVAILABLE,
        "load_error": _JOSEFNEMEC_PLAYNITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_josefnemec_playnite_available",
            "josefnemec_playnite_memory_add",
            "josefnemec_playnite_memory_search",
        ],
    }


__all__ = [
    "is_josefnemec_playnite_available",
    "josefnemec_playnite_memory_add",
    "josefnemec_playnite_memory_search",
    "josefnemec_playnite_get_info",
]

if _JOSEFNEMEC_PLAYNITE_AVAILABLE:
    _logger.info("JosefNemec/Playnite adapter configured")
else:
    _logger.debug("JosefNemec/Playnite adapter not configured")
