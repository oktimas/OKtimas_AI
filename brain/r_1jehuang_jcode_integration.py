"""jcode integration for OKTIMAS.

jcode (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/1jehuang/jcode

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R_1JEHUANG_JCODE_URL',)
_R_1JEHUANG_JCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_1JEHUANG_JCODE_ENDPOINT = _val
        break
_R_1JEHUANG_JCODE_AVAILABLE = bool(_R_1JEHUANG_JCODE_ENDPOINT)
_R_1JEHUANG_JCODE_IMPORT_ERROR = None if _R_1JEHUANG_JCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jcode adapter"
)


_logger = logging.getLogger("oktimas.r_1jehuang_jcode")


def is_r_1jehuang_jcode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_1JEHUANG_JCODE_AVAILABLE


def r_1jehuang_jcode_memory_add(text: str, namespace: str = "r_1jehuang_jcode") -> str:
    """Store a note in the OKTIMAS memory layer under the jcode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_1jehuang_jcode_memory_search(query: str, namespace: str = "r_1jehuang_jcode", k: int = 3) -> list:
    """Search OKTIMAS memory for jcode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_1jehuang_jcode_get_info() -> dict:
    """Return jcode integration info for discovery/registry."""
    return {
        "name": "jcode",
        "repo": "https://github.com/1jehuang/jcode",
        "license": "MIT",
        "kind": "adapter",
        "available": _R_1JEHUANG_JCODE_AVAILABLE,
        "load_error": _R_1JEHUANG_JCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_1jehuang_jcode_available",
            "r_1jehuang_jcode_memory_add",
            "r_1jehuang_jcode_memory_search",
        ],
    }


__all__ = [
    "is_r_1jehuang_jcode_available",
    "r_1jehuang_jcode_memory_add",
    "r_1jehuang_jcode_memory_search",
    "r_1jehuang_jcode_get_info",
]

if _R_1JEHUANG_JCODE_AVAILABLE:
    _logger.info("jcode adapter configured")
else:
    _logger.debug("jcode adapter not configured")
