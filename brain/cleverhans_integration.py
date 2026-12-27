"""CleverHans integration for OKTIMAS.

CleverHans (MIT) [B222] — optional Python package bridge with OKTIMAS memory.
https://github.com/cleverhans-lab/cleverhans

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CLEVERHANS_AVAILABLE = False
_CLEVERHANS_IMPORT_ERROR = None
try:
    import cleverhans  # type: ignore
    _CLEVERHANS_AVAILABLE = True
    _CLEVERHANS_IMPORT_ERROR = None
except Exception as exc:
    _CLEVERHANS_AVAILABLE = False
    _CLEVERHANS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cleverhans")
_ENV_REQUIRED = ()


def is_cleverhans_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CLEVERHANS_AVAILABLE


def cleverhans_memory_add(text: str, namespace: str = "cleverhans") -> str:
    """Store a note in the OKTIMAS memory layer under the CleverHans namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cleverhans_memory_search(query: str, namespace: str = "cleverhans", k: int = 3) -> list:
    """Search OKTIMAS memory for CleverHans notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cleverhans_get_info() -> dict:
    """Return CleverHans integration info for discovery/registry."""
    info = {
        "name": "CleverHans",
        "repo": "https://github.com/cleverhans-lab/cleverhans",
        "license": "MIT",
        "package": "cleverhans",
        "available": _CLEVERHANS_AVAILABLE,
        "load_error": _CLEVERHANS_IMPORT_ERROR,
        "capabilities": [
            "is_cleverhans_available",
            "cleverhans_memory_add",
            "cleverhans_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cleverhans_available",
    "cleverhans_memory_add",
    "cleverhans_memory_search",
    "cleverhans_get_info",
]

if _CLEVERHANS_AVAILABLE:
    _logger.info("CleverHans integration loaded")
else:
    _logger.debug("CleverHans not available - no-op bridge")
