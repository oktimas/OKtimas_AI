"""cockpit-tools integration for OKTIMAS.

cockpit-tools (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jlcodes99/cockpit-tools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COCKPIT_TOOLS_URL',)
_COCKPIT_TOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COCKPIT_TOOLS_ENDPOINT = _val
        break
_COCKPIT_TOOLS_AVAILABLE = bool(_COCKPIT_TOOLS_ENDPOINT)
_COCKPIT_TOOLS_IMPORT_ERROR = None if _COCKPIT_TOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cockpit-tools adapter"
)


_logger = logging.getLogger("oktimas.cockpit_tools")


def is_cockpit_tools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COCKPIT_TOOLS_AVAILABLE


def cockpit_tools_memory_add(text: str, namespace: str = "cockpit_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the cockpit-tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cockpit_tools_memory_search(query: str, namespace: str = "cockpit_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for cockpit-tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cockpit_tools_get_info() -> dict:
    """Return cockpit-tools integration info for discovery/registry."""
    return {
        "name": "cockpit-tools",
        "repo": "https://github.com/jlcodes99/cockpit-tools",
        "license": "unverified",
        "kind": "adapter",
        "available": _COCKPIT_TOOLS_AVAILABLE,
        "load_error": _COCKPIT_TOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cockpit_tools_available",
            "cockpit_tools_memory_add",
            "cockpit_tools_memory_search",
        ],
    }


__all__ = [
    "is_cockpit_tools_available",
    "cockpit_tools_memory_add",
    "cockpit_tools_memory_search",
    "cockpit_tools_get_info",
]

if _COCKPIT_TOOLS_AVAILABLE:
    _logger.info("cockpit-tools adapter configured")
else:
    _logger.debug("cockpit-tools adapter not configured")
