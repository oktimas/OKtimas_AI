"""anmol098/waka-box integration for OKTIMAS.

anmol098/waka-box (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anmol098/waka-box

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANMOL098_WAKA_BOX_URL',)
_ANMOL098_WAKA_BOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANMOL098_WAKA_BOX_ENDPOINT = _val
        break
_ANMOL098_WAKA_BOX_AVAILABLE = bool(_ANMOL098_WAKA_BOX_ENDPOINT)
_ANMOL098_WAKA_BOX_IMPORT_ERROR = None if _ANMOL098_WAKA_BOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anmol098/waka-box adapter"
)


_logger = logging.getLogger("oktimas.anmol098_waka_box")


def is_anmol098_waka_box_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANMOL098_WAKA_BOX_AVAILABLE


def anmol098_waka_box_memory_add(text: str, namespace: str = "anmol098_waka_box") -> str:
    """Store a note in the OKTIMAS memory layer under the anmol098/waka-box namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anmol098_waka_box_memory_search(query: str, namespace: str = "anmol098_waka_box", k: int = 3) -> list:
    """Search OKTIMAS memory for anmol098/waka-box notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anmol098_waka_box_get_info() -> dict:
    """Return anmol098/waka-box integration info for discovery/registry."""
    return {
        "name": "anmol098/waka-box",
        "repo": "https://github.com/anmol098/waka-box",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANMOL098_WAKA_BOX_AVAILABLE,
        "load_error": _ANMOL098_WAKA_BOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anmol098_waka_box_available",
            "anmol098_waka_box_memory_add",
            "anmol098_waka_box_memory_search",
        ],
    }


__all__ = [
    "is_anmol098_waka_box_available",
    "anmol098_waka_box_memory_add",
    "anmol098_waka_box_memory_search",
    "anmol098_waka_box_get_info",
]

if _ANMOL098_WAKA_BOX_AVAILABLE:
    _logger.info("anmol098/waka-box adapter configured")
else:
    _logger.debug("anmol098/waka-box adapter not configured")
