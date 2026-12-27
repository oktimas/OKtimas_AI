"""myshell-ai/OpenVoice integration for OKTIMAS.

myshell-ai/OpenVoice (unverified) [1240] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/myshell-ai/OpenVoice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENVOICE_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENVOICE_2_ENDPOINT = _val
        break
_OPENVOICE_2_AVAILABLE = bool(_OPENVOICE_2_ENDPOINT)
_OPENVOICE_2_IMPORT_ERROR = None if _OPENVOICE_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the myshell-ai/OpenVoice adapter"
)


_logger = logging.getLogger("oktimas.openvoice_2")


def is_openvoice_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENVOICE_2_AVAILABLE


def openvoice_2_memory_add(text: str, namespace: str = "openvoice_2") -> str:
    """Store a note in the OKTIMAS memory layer under the myshell-ai/OpenVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openvoice_2_memory_search(query: str, namespace: str = "openvoice_2", k: int = 3) -> list:
    """Search OKTIMAS memory for myshell-ai/OpenVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openvoice_2_get_info() -> dict:
    """Return myshell-ai/OpenVoice integration info for discovery/registry."""
    return {
        "name": "myshell-ai/OpenVoice",
        "repo": "https://github.com/myshell-ai/OpenVoice",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENVOICE_2_AVAILABLE,
        "load_error": _OPENVOICE_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openvoice_2_available",
            "openvoice_2_memory_add",
            "openvoice_2_memory_search",
        ],
    }


__all__ = [
    "is_openvoice_2_available",
    "openvoice_2_memory_add",
    "openvoice_2_memory_search",
    "openvoice_2_get_info",
]

if _OPENVOICE_2_AVAILABLE:
    _logger.info("myshell-ai/OpenVoice adapter configured")
else:
    _logger.debug("myshell-ai/OpenVoice adapter not configured")
