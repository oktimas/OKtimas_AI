"""FastChat integration for OKTIMAS.

FastChat (Apache-2.0) [B192] — optional Python package bridge with OKTIMAS memory.
https://github.com/lm-sys/FastChat

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FASTCHAT_AVAILABLE = False
_FASTCHAT_IMPORT_ERROR = None
try:
    import fschat  # type: ignore
    _FASTCHAT_AVAILABLE = True
    _FASTCHAT_IMPORT_ERROR = None
except Exception as exc:
    _FASTCHAT_AVAILABLE = False
    _FASTCHAT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fastchat")
_ENV_REQUIRED = ()


def is_fastchat_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FASTCHAT_AVAILABLE


def fastchat_memory_add(text: str, namespace: str = "fastchat") -> str:
    """Store a note in the OKTIMAS memory layer under the FastChat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastchat_memory_search(query: str, namespace: str = "fastchat", k: int = 3) -> list:
    """Search OKTIMAS memory for FastChat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastchat_get_info() -> dict:
    """Return FastChat integration info for discovery/registry."""
    info = {
        "name": "FastChat",
        "repo": "https://github.com/lm-sys/FastChat",
        "license": "Apache-2.0",
        "package": "fschat",
        "available": _FASTCHAT_AVAILABLE,
        "load_error": _FASTCHAT_IMPORT_ERROR,
        "capabilities": [
            "is_fastchat_available",
            "fastchat_memory_add",
            "fastchat_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fastchat_available",
    "fastchat_memory_add",
    "fastchat_memory_search",
    "fastchat_get_info",
]

if _FASTCHAT_AVAILABLE:
    _logger.info("FastChat integration loaded")
else:
    _logger.debug("FastChat not available - no-op bridge")
