"""CL4R1T4S integration for OKTIMAS.

CL4R1T4S (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/elder-plinius/CL4R1T4S

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CL4R1T4S_URL',)
_CL4R1T4S_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CL4R1T4S_ENDPOINT = _val
        break
_CL4R1T4S_AVAILABLE = bool(_CL4R1T4S_ENDPOINT)
_CL4R1T4S_IMPORT_ERROR = None if _CL4R1T4S_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CL4R1T4S adapter"
)


_logger = logging.getLogger("oktimas.cl4r1t4s")


def is_cl4r1t4s_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CL4R1T4S_AVAILABLE


def cl4r1t4s_memory_add(text: str, namespace: str = "cl4r1t4s") -> str:
    """Store a note in the OKTIMAS memory layer under the CL4R1T4S namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cl4r1t4s_memory_search(query: str, namespace: str = "cl4r1t4s", k: int = 3) -> list:
    """Search OKTIMAS memory for CL4R1T4S notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cl4r1t4s_get_info() -> dict:
    """Return CL4R1T4S integration info for discovery/registry."""
    return {
        "name": "CL4R1T4S",
        "repo": "https://github.com/elder-plinius/CL4R1T4S",
        "license": "unverified",
        "kind": "adapter",
        "available": _CL4R1T4S_AVAILABLE,
        "load_error": _CL4R1T4S_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cl4r1t4s_available",
            "cl4r1t4s_memory_add",
            "cl4r1t4s_memory_search",
        ],
    }


__all__ = [
    "is_cl4r1t4s_available",
    "cl4r1t4s_memory_add",
    "cl4r1t4s_memory_search",
    "cl4r1t4s_get_info",
]

if _CL4R1T4S_AVAILABLE:
    _logger.info("CL4R1T4S adapter configured")
else:
    _logger.debug("CL4R1T4S adapter not configured")
