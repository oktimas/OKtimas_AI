"""EmulatorJS/EmulatorJS integration for OKTIMAS.

EmulatorJS/EmulatorJS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EmulatorJS/EmulatorJS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EMULATORJS_EMULATORJS_URL',)
_EMULATORJS_EMULATORJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EMULATORJS_EMULATORJS_ENDPOINT = _val
        break
_EMULATORJS_EMULATORJS_AVAILABLE = bool(_EMULATORJS_EMULATORJS_ENDPOINT)
_EMULATORJS_EMULATORJS_IMPORT_ERROR = None if _EMULATORJS_EMULATORJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EmulatorJS/EmulatorJS adapter"
)


_logger = logging.getLogger("oktimas.emulatorjs_emulatorjs")


def is_emulatorjs_emulatorjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EMULATORJS_EMULATORJS_AVAILABLE


def emulatorjs_emulatorjs_memory_add(text: str, namespace: str = "emulatorjs_emulatorjs") -> str:
    """Store a note in the OKTIMAS memory layer under the EmulatorJS/EmulatorJS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def emulatorjs_emulatorjs_memory_search(query: str, namespace: str = "emulatorjs_emulatorjs", k: int = 3) -> list:
    """Search OKTIMAS memory for EmulatorJS/EmulatorJS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def emulatorjs_emulatorjs_get_info() -> dict:
    """Return EmulatorJS/EmulatorJS integration info for discovery/registry."""
    return {
        "name": "EmulatorJS/EmulatorJS",
        "repo": "https://github.com/EmulatorJS/EmulatorJS",
        "license": "unverified",
        "kind": "adapter",
        "available": _EMULATORJS_EMULATORJS_AVAILABLE,
        "load_error": _EMULATORJS_EMULATORJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_emulatorjs_emulatorjs_available",
            "emulatorjs_emulatorjs_memory_add",
            "emulatorjs_emulatorjs_memory_search",
        ],
    }


__all__ = [
    "is_emulatorjs_emulatorjs_available",
    "emulatorjs_emulatorjs_memory_add",
    "emulatorjs_emulatorjs_memory_search",
    "emulatorjs_emulatorjs_get_info",
]

if _EMULATORJS_EMULATORJS_AVAILABLE:
    _logger.info("EmulatorJS/EmulatorJS adapter configured")
else:
    _logger.debug("EmulatorJS/EmulatorJS adapter not configured")
