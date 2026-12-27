"""jcode integration for OKTIMAS.

jcode (MIT) [76] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/1jehuang/jcode

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JCODE_I_URL',)
_JCODE_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JCODE_I_ENDPOINT = _val
        break
_JCODE_I_AVAILABLE = bool(_JCODE_I_ENDPOINT)
_JCODE_I_IMPORT_ERROR = None if _JCODE_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jcode adapter"
)


_logger = logging.getLogger("oktimas.jcode_i")


def is_jcode_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JCODE_I_AVAILABLE


def jcode_i_memory_add(text: str, namespace: str = "jcode_i") -> str:
    """Store a note in the OKTIMAS memory layer under the jcode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jcode_i_memory_search(query: str, namespace: str = "jcode_i", k: int = 3) -> list:
    """Search OKTIMAS memory for jcode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jcode_i_get_info() -> dict:
    """Return jcode integration info for discovery/registry."""
    return {
        "name": "jcode",
        "repo": "https://github.com/1jehuang/jcode",
        "license": "MIT",
        "kind": "adapter",
        "available": _JCODE_I_AVAILABLE,
        "load_error": _JCODE_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jcode_i_available",
            "jcode_i_memory_add",
            "jcode_i_memory_search",
        ],
    }


__all__ = [
    "is_jcode_i_available",
    "jcode_i_memory_add",
    "jcode_i_memory_search",
    "jcode_i_get_info",
]

if _JCODE_I_AVAILABLE:
    _logger.info("jcode adapter configured")
else:
    _logger.debug("jcode adapter not configured")
