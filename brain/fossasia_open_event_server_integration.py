"""fossasia/open-event-server integration for OKTIMAS.

fossasia/open-event-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fossasia/open-event-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FOSSASIA_OPEN_EVENT_SERVER_URL',)
_FOSSASIA_OPEN_EVENT_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOSSASIA_OPEN_EVENT_SERVER_ENDPOINT = _val
        break
_FOSSASIA_OPEN_EVENT_SERVER_AVAILABLE = bool(_FOSSASIA_OPEN_EVENT_SERVER_ENDPOINT)
_FOSSASIA_OPEN_EVENT_SERVER_IMPORT_ERROR = None if _FOSSASIA_OPEN_EVENT_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fossasia/open-event-server adapter"
)


_logger = logging.getLogger("oktimas.fossasia_open_event_server")


def is_fossasia_open_event_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOSSASIA_OPEN_EVENT_SERVER_AVAILABLE


def fossasia_open_event_server_memory_add(text: str, namespace: str = "fossasia_open_event_server") -> str:
    """Store a note in the OKTIMAS memory layer under the fossasia/open-event-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fossasia_open_event_server_memory_search(query: str, namespace: str = "fossasia_open_event_server", k: int = 3) -> list:
    """Search OKTIMAS memory for fossasia/open-event-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fossasia_open_event_server_get_info() -> dict:
    """Return fossasia/open-event-server integration info for discovery/registry."""
    return {
        "name": "fossasia/open-event-server",
        "repo": "https://github.com/fossasia/open-event-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOSSASIA_OPEN_EVENT_SERVER_AVAILABLE,
        "load_error": _FOSSASIA_OPEN_EVENT_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fossasia_open_event_server_available",
            "fossasia_open_event_server_memory_add",
            "fossasia_open_event_server_memory_search",
        ],
    }


__all__ = [
    "is_fossasia_open_event_server_available",
    "fossasia_open_event_server_memory_add",
    "fossasia_open_event_server_memory_search",
    "fossasia_open_event_server_get_info",
]

if _FOSSASIA_OPEN_EVENT_SERVER_AVAILABLE:
    _logger.info("fossasia/open-event-server adapter configured")
else:
    _logger.debug("fossasia/open-event-server adapter not configured")
