"""AIBrix integration for OKTIMAS.

AIBrix (Apache-2.0) [352] — optional Python package bridge with OKTIMAS memory.
https://github.com/vllm-project/aibrix

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AIBRIX_AVAILABLE = False
_AIBRIX_IMPORT_ERROR = None
try:
    import aibrix  # type: ignore
    _AIBRIX_AVAILABLE = True
    _AIBRIX_IMPORT_ERROR = None
except BaseException as exc:
    _AIBRIX_AVAILABLE = False
    _AIBRIX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.aibrix")
_ENV_REQUIRED = ('AIBRIX_URL',)


def is_aibrix_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AIBRIX_AVAILABLE


def aibrix_memory_add(text: str, namespace: str = "aibrix") -> str:
    """Store a note in the OKTIMAS memory layer under the AIBrix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aibrix_memory_search(query: str, namespace: str = "aibrix", k: int = 3) -> list:
    """Search OKTIMAS memory for AIBrix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aibrix_get_info() -> dict:
    """Return AIBrix integration info for discovery/registry."""
    info = {
        "name": "AIBrix",
        "repo": "https://github.com/vllm-project/aibrix",
        "license": "Apache-2.0",
        "package": "aibrix",
        "available": _AIBRIX_AVAILABLE,
        "load_error": _AIBRIX_IMPORT_ERROR,
        "capabilities": [
            "is_aibrix_available",
            "aibrix_memory_add",
            "aibrix_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_aibrix_available",
    "aibrix_memory_add",
    "aibrix_memory_search",
    "aibrix_get_info",
]

if _AIBRIX_AVAILABLE:
    _logger.info("AIBrix integration loaded")
else:
    _logger.debug("AIBrix not available - no-op bridge")
