"""Mind2Web 2 integration for OKTIMAS.

Mind2Web 2 (unverified) [25] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OSU-NLP-Group/Mind2Web-2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIND2WEB_2_URL',)
_MIND2WEB_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIND2WEB_2_ENDPOINT = _val
        break
_MIND2WEB_2_AVAILABLE = bool(_MIND2WEB_2_ENDPOINT)
_MIND2WEB_2_IMPORT_ERROR = None if _MIND2WEB_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mind2Web 2 adapter"
)


_logger = logging.getLogger("oktimas.mind2web_2")


def is_mind2web_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIND2WEB_2_AVAILABLE


def mind2web_2_memory_add(text: str, namespace: str = "mind2web_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Mind2Web 2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mind2web_2_memory_search(query: str, namespace: str = "mind2web_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Mind2Web 2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mind2web_2_get_info() -> dict:
    """Return Mind2Web 2 integration info for discovery/registry."""
    return {
        "name": "Mind2Web 2",
        "repo": "https://github.com/OSU-NLP-Group/Mind2Web-2",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIND2WEB_2_AVAILABLE,
        "load_error": _MIND2WEB_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mind2web_2_available",
            "mind2web_2_memory_add",
            "mind2web_2_memory_search",
        ],
    }


__all__ = [
    "is_mind2web_2_available",
    "mind2web_2_memory_add",
    "mind2web_2_memory_search",
    "mind2web_2_get_info",
]

if _MIND2WEB_2_AVAILABLE:
    _logger.info("Mind2Web 2 adapter configured")
else:
    _logger.debug("Mind2Web 2 adapter not configured")
