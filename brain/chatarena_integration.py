"""chatarena integration for OKTIMAS.

chatarena (Apache-2.0) [30] — optional Python package bridge with OKTIMAS memory.
https://github.com/Farama-Foundation/chatarena

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHATARENA_AVAILABLE = False
_CHATARENA_IMPORT_ERROR = None
try:
    import chatarena  # type: ignore
    _CHATARENA_AVAILABLE = True
    _CHATARENA_IMPORT_ERROR = None
except BaseException as exc:
    _CHATARENA_AVAILABLE = False
    _CHATARENA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chatarena")
_ENV_REQUIRED = ('CHATARENA_URL',)


def is_chatarena_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHATARENA_AVAILABLE


def chatarena_memory_add(text: str, namespace: str = "chatarena") -> str:
    """Store a note in the OKTIMAS memory layer under the chatarena namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatarena_memory_search(query: str, namespace: str = "chatarena", k: int = 3) -> list:
    """Search OKTIMAS memory for chatarena notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatarena_get_info() -> dict:
    """Return chatarena integration info for discovery/registry."""
    info = {
        "name": "chatarena",
        "repo": "https://github.com/Farama-Foundation/chatarena",
        "license": "Apache-2.0",
        "package": "chatarena",
        "available": _CHATARENA_AVAILABLE,
        "load_error": _CHATARENA_IMPORT_ERROR,
        "capabilities": [
            "is_chatarena_available",
            "chatarena_memory_add",
            "chatarena_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chatarena_available",
    "chatarena_memory_add",
    "chatarena_memory_search",
    "chatarena_get_info",
]

if _CHATARENA_AVAILABLE:
    _logger.info("chatarena integration loaded")
else:
    _logger.debug("chatarena not available - no-op bridge")
