"""MycroftAI/mimic2 integration for OKTIMAS.

MycroftAI/mimic2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MycroftAI/mimic2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MYCROFTAI_MIMIC2_URL',)
_MYCROFTAI_MIMIC2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MYCROFTAI_MIMIC2_ENDPOINT = _val
        break
_MYCROFTAI_MIMIC2_AVAILABLE = bool(_MYCROFTAI_MIMIC2_ENDPOINT)
_MYCROFTAI_MIMIC2_IMPORT_ERROR = None if _MYCROFTAI_MIMIC2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MycroftAI/mimic2 adapter"
)


_logger = logging.getLogger("oktimas.mycroftai_mimic2")


def is_mycroftai_mimic2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MYCROFTAI_MIMIC2_AVAILABLE


def mycroftai_mimic2_memory_add(text: str, namespace: str = "mycroftai_mimic2") -> str:
    """Store a note in the OKTIMAS memory layer under the MycroftAI/mimic2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mycroftai_mimic2_memory_search(query: str, namespace: str = "mycroftai_mimic2", k: int = 3) -> list:
    """Search OKTIMAS memory for MycroftAI/mimic2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mycroftai_mimic2_get_info() -> dict:
    """Return MycroftAI/mimic2 integration info for discovery/registry."""
    return {
        "name": "MycroftAI/mimic2",
        "repo": "https://github.com/MycroftAI/mimic2",
        "license": "unverified",
        "kind": "adapter",
        "available": _MYCROFTAI_MIMIC2_AVAILABLE,
        "load_error": _MYCROFTAI_MIMIC2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mycroftai_mimic2_available",
            "mycroftai_mimic2_memory_add",
            "mycroftai_mimic2_memory_search",
        ],
    }


__all__ = [
    "is_mycroftai_mimic2_available",
    "mycroftai_mimic2_memory_add",
    "mycroftai_mimic2_memory_search",
    "mycroftai_mimic2_get_info",
]

if _MYCROFTAI_MIMIC2_AVAILABLE:
    _logger.info("MycroftAI/mimic2 adapter configured")
else:
    _logger.debug("MycroftAI/mimic2 adapter not configured")
