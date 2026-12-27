"""hgrecco/pint integration for OKTIMAS.

hgrecco/pint (unverified) [1305] — optional Python package bridge with OKTIMAS memory.
https://github.com/hgrecco/pint

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PINT_AVAILABLE = False
_PINT_IMPORT_ERROR = None
try:
    import pint  # type: ignore
    _PINT_AVAILABLE = True
    _PINT_IMPORT_ERROR = None
except BaseException as exc:
    _PINT_AVAILABLE = False
    _PINT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pint")
_ENV_REQUIRED = ()


def is_pint_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PINT_AVAILABLE


def pint_memory_add(text: str, namespace: str = "pint") -> str:
    """Store a note in the OKTIMAS memory layer under the hgrecco/pint namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pint_memory_search(query: str, namespace: str = "pint", k: int = 3) -> list:
    """Search OKTIMAS memory for hgrecco/pint notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pint_get_info() -> dict:
    """Return hgrecco/pint integration info for discovery/registry."""
    info = {
        "name": "hgrecco/pint",
        "repo": "https://github.com/hgrecco/pint",
        "license": "unverified",
        "package": "Pint",
        "available": _PINT_AVAILABLE,
        "load_error": _PINT_IMPORT_ERROR,
        "capabilities": [
            "is_pint_available",
            "pint_memory_add",
            "pint_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pint_available",
    "pint_memory_add",
    "pint_memory_search",
    "pint_get_info",
]

if _PINT_AVAILABLE:
    _logger.info("hgrecco/pint integration loaded")
else:
    _logger.debug("hgrecco/pint not available - no-op bridge")
