"""flutter_server_box integration for OKTIMAS.

flutter_server_box (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lollipopkit/flutter_server_box

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLUTTER_SERVER_BOX_URL',)
_FLUTTER_SERVER_BOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLUTTER_SERVER_BOX_ENDPOINT = _val
        break
_FLUTTER_SERVER_BOX_AVAILABLE = bool(_FLUTTER_SERVER_BOX_ENDPOINT)
_FLUTTER_SERVER_BOX_IMPORT_ERROR = None if _FLUTTER_SERVER_BOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the flutter_server_box adapter"
)


_logger = logging.getLogger("oktimas.flutter_server_box")


def is_flutter_server_box_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLUTTER_SERVER_BOX_AVAILABLE


def flutter_server_box_memory_add(text: str, namespace: str = "flutter_server_box") -> str:
    """Store a note in the OKTIMAS memory layer under the flutter_server_box namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flutter_server_box_memory_search(query: str, namespace: str = "flutter_server_box", k: int = 3) -> list:
    """Search OKTIMAS memory for flutter_server_box notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flutter_server_box_get_info() -> dict:
    """Return flutter_server_box integration info for discovery/registry."""
    return {
        "name": "flutter_server_box",
        "repo": "https://github.com/lollipopkit/flutter_server_box",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLUTTER_SERVER_BOX_AVAILABLE,
        "load_error": _FLUTTER_SERVER_BOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flutter_server_box_available",
            "flutter_server_box_memory_add",
            "flutter_server_box_memory_search",
        ],
    }


__all__ = [
    "is_flutter_server_box_available",
    "flutter_server_box_memory_add",
    "flutter_server_box_memory_search",
    "flutter_server_box_get_info",
]

if _FLUTTER_SERVER_BOX_AVAILABLE:
    _logger.info("flutter_server_box adapter configured")
else:
    _logger.debug("flutter_server_box adapter not configured")
