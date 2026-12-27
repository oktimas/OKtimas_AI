"""SecLists integration for OKTIMAS.

SecLists (unverified) [450] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/danielmiessler/SecLists

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SECLISTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SECLISTS_ENDPOINT = _val
        break
_SECLISTS_AVAILABLE = bool(_SECLISTS_ENDPOINT)
_SECLISTS_IMPORT_ERROR = None if _SECLISTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SecLists adapter"
)


_logger = logging.getLogger("oktimas.seclists")


def is_seclists_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SECLISTS_AVAILABLE


def seclists_memory_add(text: str, namespace: str = "seclists") -> str:
    """Store a note in the OKTIMAS memory layer under the SecLists namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def seclists_memory_search(query: str, namespace: str = "seclists", k: int = 3) -> list:
    """Search OKTIMAS memory for SecLists notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def seclists_get_info() -> dict:
    """Return SecLists integration info for discovery/registry."""
    return {
        "name": "SecLists",
        "repo": "https://github.com/danielmiessler/SecLists",
        "license": "unverified",
        "kind": "adapter",
        "available": _SECLISTS_AVAILABLE,
        "load_error": _SECLISTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_seclists_available",
            "seclists_memory_add",
            "seclists_memory_search",
        ],
    }


__all__ = [
    "is_seclists_available",
    "seclists_memory_add",
    "seclists_memory_search",
    "seclists_get_info",
]

if _SECLISTS_AVAILABLE:
    _logger.info("SecLists adapter configured")
else:
    _logger.debug("SecLists adapter not configured")
