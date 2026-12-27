"""MAI-UI integration for OKTIMAS.

MAI-UI (unverified) [119] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Tongyi-MAI/MAI-UI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAI_UI_URL',)
_MAI_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAI_UI_ENDPOINT = _val
        break
_MAI_UI_AVAILABLE = bool(_MAI_UI_ENDPOINT)
_MAI_UI_IMPORT_ERROR = None if _MAI_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MAI-UI adapter"
)


_logger = logging.getLogger("oktimas.mai_ui")


def is_mai_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAI_UI_AVAILABLE


def mai_ui_memory_add(text: str, namespace: str = "mai_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the MAI-UI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mai_ui_memory_search(query: str, namespace: str = "mai_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for MAI-UI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mai_ui_get_info() -> dict:
    """Return MAI-UI integration info for discovery/registry."""
    return {
        "name": "MAI-UI",
        "repo": "https://github.com/Tongyi-MAI/MAI-UI",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAI_UI_AVAILABLE,
        "load_error": _MAI_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mai_ui_available",
            "mai_ui_memory_add",
            "mai_ui_memory_search",
        ],
    }


__all__ = [
    "is_mai_ui_available",
    "mai_ui_memory_add",
    "mai_ui_memory_search",
    "mai_ui_get_info",
]

if _MAI_UI_AVAILABLE:
    _logger.info("MAI-UI adapter configured")
else:
    _logger.debug("MAI-UI adapter not configured")
