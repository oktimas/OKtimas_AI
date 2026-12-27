"""EmotiVoice integration for OKTIMAS.

EmotiVoice (Apache-2.0) [51] — optional Python package bridge with OKTIMAS memory.
https://github.com/netease-youdao/EmotiVoice

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EMOTIVOICE_AVAILABLE = False
_EMOTIVOICE_IMPORT_ERROR = None
try:
    import emotivoice  # type: ignore
    _EMOTIVOICE_AVAILABLE = True
    _EMOTIVOICE_IMPORT_ERROR = None
except BaseException as exc:
    _EMOTIVOICE_AVAILABLE = False
    _EMOTIVOICE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.emotivoice")
_ENV_REQUIRED = ('EMOTIVOICE_URL',)


def is_emotivoice_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EMOTIVOICE_AVAILABLE


def emotivoice_memory_add(text: str, namespace: str = "emotivoice") -> str:
    """Store a note in the OKTIMAS memory layer under the EmotiVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def emotivoice_memory_search(query: str, namespace: str = "emotivoice", k: int = 3) -> list:
    """Search OKTIMAS memory for EmotiVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def emotivoice_get_info() -> dict:
    """Return EmotiVoice integration info for discovery/registry."""
    info = {
        "name": "EmotiVoice",
        "repo": "https://github.com/netease-youdao/EmotiVoice",
        "license": "Apache-2.0",
        "package": "EmotiVoice",
        "available": _EMOTIVOICE_AVAILABLE,
        "load_error": _EMOTIVOICE_IMPORT_ERROR,
        "capabilities": [
            "is_emotivoice_available",
            "emotivoice_memory_add",
            "emotivoice_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_emotivoice_available",
    "emotivoice_memory_add",
    "emotivoice_memory_search",
    "emotivoice_get_info",
]

if _EMOTIVOICE_AVAILABLE:
    _logger.info("EmotiVoice integration loaded")
else:
    _logger.debug("EmotiVoice not available - no-op bridge")
