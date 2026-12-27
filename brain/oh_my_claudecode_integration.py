"""oh-my-claudecode integration for OKTIMAS.

oh-my-claudecode (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yeachan-heo/oh-my-claudecode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OH_MY_CLAUDECODE_URL',)
_OH_MY_CLAUDECODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OH_MY_CLAUDECODE_ENDPOINT = _val
        break
_OH_MY_CLAUDECODE_AVAILABLE = bool(_OH_MY_CLAUDECODE_ENDPOINT)
_OH_MY_CLAUDECODE_IMPORT_ERROR = None if _OH_MY_CLAUDECODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oh-my-claudecode adapter"
)


_logger = logging.getLogger("oktimas.oh_my_claudecode")


def is_oh_my_claudecode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OH_MY_CLAUDECODE_AVAILABLE


def oh_my_claudecode_memory_add(text: str, namespace: str = "oh_my_claudecode") -> str:
    """Store a note in the OKTIMAS memory layer under the oh-my-claudecode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oh_my_claudecode_memory_search(query: str, namespace: str = "oh_my_claudecode", k: int = 3) -> list:
    """Search OKTIMAS memory for oh-my-claudecode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oh_my_claudecode_get_info() -> dict:
    """Return oh-my-claudecode integration info for discovery/registry."""
    return {
        "name": "oh-my-claudecode",
        "repo": "https://github.com/yeachan-heo/oh-my-claudecode",
        "license": "unverified",
        "kind": "adapter",
        "available": _OH_MY_CLAUDECODE_AVAILABLE,
        "load_error": _OH_MY_CLAUDECODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oh_my_claudecode_available",
            "oh_my_claudecode_memory_add",
            "oh_my_claudecode_memory_search",
        ],
    }


__all__ = [
    "is_oh_my_claudecode_available",
    "oh_my_claudecode_memory_add",
    "oh_my_claudecode_memory_search",
    "oh_my_claudecode_get_info",
]

if _OH_MY_CLAUDECODE_AVAILABLE:
    _logger.info("oh-my-claudecode adapter configured")
else:
    _logger.debug("oh-my-claudecode adapter not configured")
