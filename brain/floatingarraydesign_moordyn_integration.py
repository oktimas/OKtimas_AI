"""FloatingArrayDesign/MoorDyn integration for OKTIMAS.

FloatingArrayDesign/MoorDyn (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FloatingArrayDesign/MoorDyn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLOATINGARRAYDESIGN_MOORDYN_URL',)
_FLOATINGARRAYDESIGN_MOORDYN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLOATINGARRAYDESIGN_MOORDYN_ENDPOINT = _val
        break
_FLOATINGARRAYDESIGN_MOORDYN_AVAILABLE = bool(_FLOATINGARRAYDESIGN_MOORDYN_ENDPOINT)
_FLOATINGARRAYDESIGN_MOORDYN_IMPORT_ERROR = None if _FLOATINGARRAYDESIGN_MOORDYN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FloatingArrayDesign/MoorDyn adapter"
)


_logger = logging.getLogger("oktimas.floatingarraydesign_moordyn")


def is_floatingarraydesign_moordyn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLOATINGARRAYDESIGN_MOORDYN_AVAILABLE


def floatingarraydesign_moordyn_memory_add(text: str, namespace: str = "floatingarraydesign_moordyn") -> str:
    """Store a note in the OKTIMAS memory layer under the FloatingArrayDesign/MoorDyn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def floatingarraydesign_moordyn_memory_search(query: str, namespace: str = "floatingarraydesign_moordyn", k: int = 3) -> list:
    """Search OKTIMAS memory for FloatingArrayDesign/MoorDyn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def floatingarraydesign_moordyn_get_info() -> dict:
    """Return FloatingArrayDesign/MoorDyn integration info for discovery/registry."""
    return {
        "name": "FloatingArrayDesign/MoorDyn",
        "repo": "https://github.com/FloatingArrayDesign/MoorDyn",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLOATINGARRAYDESIGN_MOORDYN_AVAILABLE,
        "load_error": _FLOATINGARRAYDESIGN_MOORDYN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_floatingarraydesign_moordyn_available",
            "floatingarraydesign_moordyn_memory_add",
            "floatingarraydesign_moordyn_memory_search",
        ],
    }


__all__ = [
    "is_floatingarraydesign_moordyn_available",
    "floatingarraydesign_moordyn_memory_add",
    "floatingarraydesign_moordyn_memory_search",
    "floatingarraydesign_moordyn_get_info",
]

if _FLOATINGARRAYDESIGN_MOORDYN_AVAILABLE:
    _logger.info("FloatingArrayDesign/MoorDyn adapter configured")
else:
    _logger.debug("FloatingArrayDesign/MoorDyn adapter not configured")
