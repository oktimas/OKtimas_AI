"""DemoGPT integration for OKTIMAS.

DemoGPT (MIT) [51] — optional Python package bridge with OKTIMAS memory.
https://github.com/melih-unsal/DemoGPT

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEMOGPT_AVAILABLE = False
_DEMOGPT_IMPORT_ERROR = None
try:
    import demogpt  # type: ignore
    _DEMOGPT_AVAILABLE = True
    _DEMOGPT_IMPORT_ERROR = None
except BaseException as exc:
    _DEMOGPT_AVAILABLE = False
    _DEMOGPT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.demogpt")
_ENV_REQUIRED = ('DEMOGPT_URL',)


def is_demogpt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEMOGPT_AVAILABLE


def demogpt_memory_add(text: str, namespace: str = "demogpt") -> str:
    """Store a note in the OKTIMAS memory layer under the DemoGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def demogpt_memory_search(query: str, namespace: str = "demogpt", k: int = 3) -> list:
    """Search OKTIMAS memory for DemoGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def demogpt_get_info() -> dict:
    """Return DemoGPT integration info for discovery/registry."""
    info = {
        "name": "DemoGPT",
        "repo": "https://github.com/melih-unsal/DemoGPT",
        "license": "MIT",
        "package": "demogpt",
        "available": _DEMOGPT_AVAILABLE,
        "load_error": _DEMOGPT_IMPORT_ERROR,
        "capabilities": [
            "is_demogpt_available",
            "demogpt_memory_add",
            "demogpt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_demogpt_available",
    "demogpt_memory_add",
    "demogpt_memory_search",
    "demogpt_get_info",
]

if _DEMOGPT_AVAILABLE:
    _logger.info("DemoGPT integration loaded")
else:
    _logger.debug("DemoGPT not available - no-op bridge")
