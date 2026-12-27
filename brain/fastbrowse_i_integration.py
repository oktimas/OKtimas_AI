"""fastbrowse integration for OKTIMAS.

fastbrowse (MIT) [35] — optional Python package bridge with OKTIMAS memory.
https://github.com/agent-labs-dev/fastbrowse

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FASTBROWSE_I_AVAILABLE = False
_FASTBROWSE_I_IMPORT_ERROR = None
try:
    import fastbrowse  # type: ignore
    _FASTBROWSE_I_AVAILABLE = True
    _FASTBROWSE_I_IMPORT_ERROR = None
except BaseException as exc:
    _FASTBROWSE_I_AVAILABLE = False
    _FASTBROWSE_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fastbrowse_i")
_ENV_REQUIRED = ('FASTBROWSE_I_URL',)


def is_fastbrowse_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FASTBROWSE_I_AVAILABLE


def fastbrowse_i_memory_add(text: str, namespace: str = "fastbrowse_i") -> str:
    """Store a note in the OKTIMAS memory layer under the fastbrowse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastbrowse_i_memory_search(query: str, namespace: str = "fastbrowse_i", k: int = 3) -> list:
    """Search OKTIMAS memory for fastbrowse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastbrowse_i_get_info() -> dict:
    """Return fastbrowse integration info for discovery/registry."""
    info = {
        "name": "fastbrowse",
        "repo": "https://github.com/agent-labs-dev/fastbrowse",
        "license": "MIT",
        "package": "fastbrowse",
        "available": _FASTBROWSE_I_AVAILABLE,
        "load_error": _FASTBROWSE_I_IMPORT_ERROR,
        "capabilities": [
            "is_fastbrowse_i_available",
            "fastbrowse_i_memory_add",
            "fastbrowse_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fastbrowse_i_available",
    "fastbrowse_i_memory_add",
    "fastbrowse_i_memory_search",
    "fastbrowse_i_get_info",
]

if _FASTBROWSE_I_AVAILABLE:
    _logger.info("fastbrowse integration loaded")
else:
    _logger.debug("fastbrowse not available - no-op bridge")
