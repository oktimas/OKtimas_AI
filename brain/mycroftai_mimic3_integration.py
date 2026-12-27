"""MycroftAI/mimic3 integration for OKTIMAS.

MycroftAI/mimic3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MycroftAI/mimic3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MYCROFTAI_MIMIC3_URL',)
_MYCROFTAI_MIMIC3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MYCROFTAI_MIMIC3_ENDPOINT = _val
        break
_MYCROFTAI_MIMIC3_AVAILABLE = bool(_MYCROFTAI_MIMIC3_ENDPOINT)
_MYCROFTAI_MIMIC3_IMPORT_ERROR = None if _MYCROFTAI_MIMIC3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MycroftAI/mimic3 adapter"
)


_logger = logging.getLogger("oktimas.mycroftai_mimic3")


def is_mycroftai_mimic3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MYCROFTAI_MIMIC3_AVAILABLE


def mycroftai_mimic3_memory_add(text: str, namespace: str = "mycroftai_mimic3") -> str:
    """Store a note in the OKTIMAS memory layer under the MycroftAI/mimic3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mycroftai_mimic3_memory_search(query: str, namespace: str = "mycroftai_mimic3", k: int = 3) -> list:
    """Search OKTIMAS memory for MycroftAI/mimic3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mycroftai_mimic3_get_info() -> dict:
    """Return MycroftAI/mimic3 integration info for discovery/registry."""
    return {
        "name": "MycroftAI/mimic3",
        "repo": "https://github.com/MycroftAI/mimic3",
        "license": "unverified",
        "kind": "adapter",
        "available": _MYCROFTAI_MIMIC3_AVAILABLE,
        "load_error": _MYCROFTAI_MIMIC3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mycroftai_mimic3_available",
            "mycroftai_mimic3_memory_add",
            "mycroftai_mimic3_memory_search",
        ],
    }


__all__ = [
    "is_mycroftai_mimic3_available",
    "mycroftai_mimic3_memory_add",
    "mycroftai_mimic3_memory_search",
    "mycroftai_mimic3_get_info",
]

if _MYCROFTAI_MIMIC3_AVAILABLE:
    _logger.info("MycroftAI/mimic3 adapter configured")
else:
    _logger.debug("MycroftAI/mimic3 adapter not configured")
