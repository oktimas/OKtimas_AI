"""kicad/code integration for OKTIMAS.

kicad/code (unverified) [1267] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kicad/code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODE_ENDPOINT = _val
        break
_CODE_AVAILABLE = bool(_CODE_ENDPOINT)
_CODE_IMPORT_ERROR = None if _CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kicad/code adapter"
)


_logger = logging.getLogger("oktimas.code")


def is_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODE_AVAILABLE


def code_memory_add(text: str, namespace: str = "code") -> str:
    """Store a note in the OKTIMAS memory layer under the kicad/code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def code_memory_search(query: str, namespace: str = "code", k: int = 3) -> list:
    """Search OKTIMAS memory for kicad/code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def code_get_info() -> dict:
    """Return kicad/code integration info for discovery/registry."""
    return {
        "name": "kicad/code",
        "repo": "https://github.com/kicad/code",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODE_AVAILABLE,
        "load_error": _CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_code_available",
            "code_memory_add",
            "code_memory_search",
        ],
    }


__all__ = [
    "is_code_available",
    "code_memory_add",
    "code_memory_search",
    "code_get_info",
]

if _CODE_AVAILABLE:
    _logger.info("kicad/code adapter configured")
else:
    _logger.debug("kicad/code adapter not configured")
