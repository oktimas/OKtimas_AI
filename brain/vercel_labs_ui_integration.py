"""ui integration for OKTIMAS.

ui (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel-labs/ui

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VERCEL_LABS_UI_URL',)
_VERCEL_LABS_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VERCEL_LABS_UI_ENDPOINT = _val
        break
_VERCEL_LABS_UI_AVAILABLE = bool(_VERCEL_LABS_UI_ENDPOINT)
_VERCEL_LABS_UI_IMPORT_ERROR = None if _VERCEL_LABS_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ui adapter"
)


_logger = logging.getLogger("oktimas.vercel_labs_ui")


def is_vercel_labs_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VERCEL_LABS_UI_AVAILABLE


def vercel_labs_ui_memory_add(text: str, namespace: str = "vercel_labs_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vercel_labs_ui_memory_search(query: str, namespace: str = "vercel_labs_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vercel_labs_ui_get_info() -> dict:
    """Return ui integration info for discovery/registry."""
    return {
        "name": "ui",
        "repo": "https://github.com/vercel-labs/ui",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _VERCEL_LABS_UI_AVAILABLE,
        "load_error": _VERCEL_LABS_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vercel_labs_ui_available",
            "vercel_labs_ui_memory_add",
            "vercel_labs_ui_memory_search",
        ],
    }


__all__ = [
    "is_vercel_labs_ui_available",
    "vercel_labs_ui_memory_add",
    "vercel_labs_ui_memory_search",
    "vercel_labs_ui_get_info",
]

if _VERCEL_LABS_UI_AVAILABLE:
    _logger.info("ui adapter configured")
else:
    _logger.debug("ui adapter not configured")
