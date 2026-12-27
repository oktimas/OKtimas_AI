"""gs-quant integration for OKTIMAS.

gs-quant (Apache-2.0) [607] — optional Python package bridge with OKTIMAS memory.
https://github.com/goldmansachs/gs-quant

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GS_QUANT_AVAILABLE = False
_GS_QUANT_IMPORT_ERROR = None
try:
    import gs_quant  # type: ignore
    _GS_QUANT_AVAILABLE = True
    _GS_QUANT_IMPORT_ERROR = None
except BaseException as exc:
    _GS_QUANT_AVAILABLE = False
    _GS_QUANT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gs_quant")
_ENV_REQUIRED = ()


def is_gs_quant_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GS_QUANT_AVAILABLE


def gs_quant_memory_add(text: str, namespace: str = "gs_quant") -> str:
    """Store a note in the OKTIMAS memory layer under the gs-quant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gs_quant_memory_search(query: str, namespace: str = "gs_quant", k: int = 3) -> list:
    """Search OKTIMAS memory for gs-quant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gs_quant_get_info() -> dict:
    """Return gs-quant integration info for discovery/registry."""
    info = {
        "name": "gs-quant",
        "repo": "https://github.com/goldmansachs/gs-quant",
        "license": "Apache-2.0",
        "package": "gs-quant",
        "available": _GS_QUANT_AVAILABLE,
        "load_error": _GS_QUANT_IMPORT_ERROR,
        "capabilities": [
            "is_gs_quant_available",
            "gs_quant_memory_add",
            "gs_quant_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gs_quant_available",
    "gs_quant_memory_add",
    "gs_quant_memory_search",
    "gs_quant_get_info",
]

if _GS_QUANT_AVAILABLE:
    _logger.info("gs-quant integration loaded")
else:
    _logger.debug("gs-quant not available - no-op bridge")
