"""MycroftAI/mycroft-precise integration for OKTIMAS.

MycroftAI/mycroft-precise (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MycroftAI/mycroft-precise

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MYCROFTAI_MYCROFT_PRECISE_URL',)
_MYCROFTAI_MYCROFT_PRECISE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MYCROFTAI_MYCROFT_PRECISE_ENDPOINT = _val
        break
_MYCROFTAI_MYCROFT_PRECISE_AVAILABLE = bool(_MYCROFTAI_MYCROFT_PRECISE_ENDPOINT)
_MYCROFTAI_MYCROFT_PRECISE_IMPORT_ERROR = None if _MYCROFTAI_MYCROFT_PRECISE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MycroftAI/mycroft-precise adapter"
)


_logger = logging.getLogger("oktimas.mycroftai_mycroft_precise")


def is_mycroftai_mycroft_precise_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MYCROFTAI_MYCROFT_PRECISE_AVAILABLE


def mycroftai_mycroft_precise_memory_add(text: str, namespace: str = "mycroftai_mycroft_precise") -> str:
    """Store a note in the OKTIMAS memory layer under the MycroftAI/mycroft-precise namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mycroftai_mycroft_precise_memory_search(query: str, namespace: str = "mycroftai_mycroft_precise", k: int = 3) -> list:
    """Search OKTIMAS memory for MycroftAI/mycroft-precise notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mycroftai_mycroft_precise_get_info() -> dict:
    """Return MycroftAI/mycroft-precise integration info for discovery/registry."""
    return {
        "name": "MycroftAI/mycroft-precise",
        "repo": "https://github.com/MycroftAI/mycroft-precise",
        "license": "unverified",
        "kind": "adapter",
        "available": _MYCROFTAI_MYCROFT_PRECISE_AVAILABLE,
        "load_error": _MYCROFTAI_MYCROFT_PRECISE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mycroftai_mycroft_precise_available",
            "mycroftai_mycroft_precise_memory_add",
            "mycroftai_mycroft_precise_memory_search",
        ],
    }


__all__ = [
    "is_mycroftai_mycroft_precise_available",
    "mycroftai_mycroft_precise_memory_add",
    "mycroftai_mycroft_precise_memory_search",
    "mycroftai_mycroft_precise_get_info",
]

if _MYCROFTAI_MYCROFT_PRECISE_AVAILABLE:
    _logger.info("MycroftAI/mycroft-precise adapter configured")
else:
    _logger.debug("MycroftAI/mycroft-precise adapter not configured")
