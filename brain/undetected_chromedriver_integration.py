"""undetected-chromedriver integration for OKTIMAS.

undetected-chromedriver (GPL-3.0) [B80] — optional Python package bridge with OKTIMAS memory.
https://github.com/ultrafunkamsterdam/undetected-chromedriver

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UNDETECTED_CHROMEDRIVER_AVAILABLE = False
_UNDETECTED_CHROMEDRIVER_IMPORT_ERROR = None
try:
    import undetected_chromedriver  # type: ignore
    _UNDETECTED_CHROMEDRIVER_AVAILABLE = True
    _UNDETECTED_CHROMEDRIVER_IMPORT_ERROR = None
except Exception as exc:
    _UNDETECTED_CHROMEDRIVER_AVAILABLE = False
    _UNDETECTED_CHROMEDRIVER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.undetected_chromedriver")
_ENV_REQUIRED = ()


def is_undetected_chromedriver_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UNDETECTED_CHROMEDRIVER_AVAILABLE


def undetected_chromedriver_memory_add(text: str, namespace: str = "undetected_chromedriver") -> str:
    """Store a note in the OKTIMAS memory layer under the undetected-chromedriver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def undetected_chromedriver_memory_search(query: str, namespace: str = "undetected_chromedriver", k: int = 3) -> list:
    """Search OKTIMAS memory for undetected-chromedriver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def undetected_chromedriver_get_info() -> dict:
    """Return undetected-chromedriver integration info for discovery/registry."""
    info = {
        "name": "undetected-chromedriver",
        "repo": "https://github.com/ultrafunkamsterdam/undetected-chromedriver",
        "license": "GPL-3.0",
        "package": "undetected-chromedriver",
        "available": _UNDETECTED_CHROMEDRIVER_AVAILABLE,
        "load_error": _UNDETECTED_CHROMEDRIVER_IMPORT_ERROR,
        "capabilities": [
            "is_undetected_chromedriver_available",
            "undetected_chromedriver_memory_add",
            "undetected_chromedriver_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_undetected_chromedriver_available",
    "undetected_chromedriver_memory_add",
    "undetected_chromedriver_memory_search",
    "undetected_chromedriver_get_info",
]

if _UNDETECTED_CHROMEDRIVER_AVAILABLE:
    _logger.info("undetected-chromedriver integration loaded")
else:
    _logger.debug("undetected-chromedriver not available - no-op bridge")
