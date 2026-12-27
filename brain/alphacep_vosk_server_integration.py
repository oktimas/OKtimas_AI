"""alphacep/vosk-server integration for OKTIMAS.

alphacep/vosk-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alphacep/vosk-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALPHACEP_VOSK_SERVER_URL',)
_ALPHACEP_VOSK_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALPHACEP_VOSK_SERVER_ENDPOINT = _val
        break
_ALPHACEP_VOSK_SERVER_AVAILABLE = bool(_ALPHACEP_VOSK_SERVER_ENDPOINT)
_ALPHACEP_VOSK_SERVER_IMPORT_ERROR = None if _ALPHACEP_VOSK_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the alphacep/vosk-server adapter"
)


_logger = logging.getLogger("oktimas.alphacep_vosk_server")


def is_alphacep_vosk_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALPHACEP_VOSK_SERVER_AVAILABLE


def alphacep_vosk_server_memory_add(text: str, namespace: str = "alphacep_vosk_server") -> str:
    """Store a note in the OKTIMAS memory layer under the alphacep/vosk-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alphacep_vosk_server_memory_search(query: str, namespace: str = "alphacep_vosk_server", k: int = 3) -> list:
    """Search OKTIMAS memory for alphacep/vosk-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alphacep_vosk_server_get_info() -> dict:
    """Return alphacep/vosk-server integration info for discovery/registry."""
    return {
        "name": "alphacep/vosk-server",
        "repo": "https://github.com/alphacep/vosk-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALPHACEP_VOSK_SERVER_AVAILABLE,
        "load_error": _ALPHACEP_VOSK_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_alphacep_vosk_server_available",
            "alphacep_vosk_server_memory_add",
            "alphacep_vosk_server_memory_search",
        ],
    }


__all__ = [
    "is_alphacep_vosk_server_available",
    "alphacep_vosk_server_memory_add",
    "alphacep_vosk_server_memory_search",
    "alphacep_vosk_server_get_info",
]

if _ALPHACEP_VOSK_SERVER_AVAILABLE:
    _logger.info("alphacep/vosk-server adapter configured")
else:
    _logger.debug("alphacep/vosk-server adapter not configured")
