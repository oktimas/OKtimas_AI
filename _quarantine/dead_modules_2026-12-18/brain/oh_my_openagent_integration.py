"""oh-my-openagent integration for OKTIMAS.

oh-my-openagent (NOASSERTION) [3] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/code-yeongyu/oh-my-openagent

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OH_MY_OPENAGENT_URL',)
_OH_MY_OPENAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OH_MY_OPENAGENT_ENDPOINT = _val
        break
_OH_MY_OPENAGENT_AVAILABLE = bool(_OH_MY_OPENAGENT_ENDPOINT)
_OH_MY_OPENAGENT_IMPORT_ERROR = None if _OH_MY_OPENAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oh-my-openagent adapter"
)


_logger = logging.getLogger("oktimas.oh_my_openagent")


def is_oh_my_openagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OH_MY_OPENAGENT_AVAILABLE


def oh_my_openagent_memory_add(text: str, namespace: str = "oh_my_openagent") -> str:
    """Store a note in the OKTIMAS memory layer under the oh-my-openagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oh_my_openagent_memory_search(query: str, namespace: str = "oh_my_openagent", k: int = 3) -> list:
    """Search OKTIMAS memory for oh-my-openagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oh_my_openagent_get_info() -> dict:
    """Return oh-my-openagent integration info for discovery/registry."""
    return {
        "name": "oh-my-openagent",
        "repo": "https://github.com/code-yeongyu/oh-my-openagent",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _OH_MY_OPENAGENT_AVAILABLE,
        "load_error": _OH_MY_OPENAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oh_my_openagent_available",
            "oh_my_openagent_memory_add",
            "oh_my_openagent_memory_search",
        ],
    }


__all__ = [
    "is_oh_my_openagent_available",
    "oh_my_openagent_memory_add",
    "oh_my_openagent_memory_search",
    "oh_my_openagent_get_info",
]

if _OH_MY_OPENAGENT_AVAILABLE:
    _logger.info("oh-my-openagent adapter configured")
else:
    _logger.debug("oh-my-openagent adapter not configured")
