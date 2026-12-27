"""shadcn/ui integration for OKTIMAS.

shadcn/ui (unverified) [1199] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shadcn-ui/ui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_UI_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UI_2_ENDPOINT = _val
        break
_UI_2_AVAILABLE = bool(_UI_2_ENDPOINT)
_UI_2_IMPORT_ERROR = None if _UI_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the shadcn/ui adapter"
)


_logger = logging.getLogger("oktimas.ui_2")


def is_ui_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UI_2_AVAILABLE


def ui_2_memory_add(text: str, namespace: str = "ui_2") -> str:
    """Store a note in the OKTIMAS memory layer under the shadcn/ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ui_2_memory_search(query: str, namespace: str = "ui_2", k: int = 3) -> list:
    """Search OKTIMAS memory for shadcn/ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ui_2_get_info() -> dict:
    """Return shadcn/ui integration info for discovery/registry."""
    return {
        "name": "shadcn/ui",
        "repo": "https://github.com/shadcn-ui/ui",
        "license": "unverified",
        "kind": "adapter",
        "available": _UI_2_AVAILABLE,
        "load_error": _UI_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ui_2_available",
            "ui_2_memory_add",
            "ui_2_memory_search",
        ],
    }


__all__ = [
    "is_ui_2_available",
    "ui_2_memory_add",
    "ui_2_memory_search",
    "ui_2_get_info",
]

if _UI_2_AVAILABLE:
    _logger.info("shadcn/ui adapter configured")
else:
    _logger.debug("shadcn/ui adapter not configured")
