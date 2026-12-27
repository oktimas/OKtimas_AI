"""REMnux/distro integration for OKTIMAS.

REMnux/distro (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/REMnux/distro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REMNUX_DISTRO_URL',)
_REMNUX_DISTRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REMNUX_DISTRO_ENDPOINT = _val
        break
_REMNUX_DISTRO_AVAILABLE = bool(_REMNUX_DISTRO_ENDPOINT)
_REMNUX_DISTRO_IMPORT_ERROR = None if _REMNUX_DISTRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the REMnux/distro adapter"
)


_logger = logging.getLogger("oktimas.remnux_distro")


def is_remnux_distro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REMNUX_DISTRO_AVAILABLE


def remnux_distro_memory_add(text: str, namespace: str = "remnux_distro") -> str:
    """Store a note in the OKTIMAS memory layer under the REMnux/distro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def remnux_distro_memory_search(query: str, namespace: str = "remnux_distro", k: int = 3) -> list:
    """Search OKTIMAS memory for REMnux/distro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def remnux_distro_get_info() -> dict:
    """Return REMnux/distro integration info for discovery/registry."""
    return {
        "name": "REMnux/distro",
        "repo": "https://github.com/REMnux/distro",
        "license": "unverified",
        "kind": "adapter",
        "available": _REMNUX_DISTRO_AVAILABLE,
        "load_error": _REMNUX_DISTRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_remnux_distro_available",
            "remnux_distro_memory_add",
            "remnux_distro_memory_search",
        ],
    }


__all__ = [
    "is_remnux_distro_available",
    "remnux_distro_memory_add",
    "remnux_distro_memory_search",
    "remnux_distro_get_info",
]

if _REMNUX_DISTRO_AVAILABLE:
    _logger.info("REMnux/distro adapter configured")
else:
    _logger.debug("REMnux/distro adapter not configured")
