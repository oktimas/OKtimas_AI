"""FinanceToolkit integration for OKTIMAS.

FinanceToolkit (MIT) [595] — optional Python package bridge with OKTIMAS memory.
https://github.com/JerBouma/FinanceToolkit

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FINANCETOOLKIT_AVAILABLE = False
_FINANCETOOLKIT_IMPORT_ERROR = None
try:
    import financetoolkit  # type: ignore
    _FINANCETOOLKIT_AVAILABLE = True
    _FINANCETOOLKIT_IMPORT_ERROR = None
except BaseException as exc:
    _FINANCETOOLKIT_AVAILABLE = False
    _FINANCETOOLKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.financetoolkit")
_ENV_REQUIRED = ()


def is_financetoolkit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FINANCETOOLKIT_AVAILABLE


def financetoolkit_memory_add(text: str, namespace: str = "financetoolkit") -> str:
    """Store a note in the OKTIMAS memory layer under the FinanceToolkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def financetoolkit_memory_search(query: str, namespace: str = "financetoolkit", k: int = 3) -> list:
    """Search OKTIMAS memory for FinanceToolkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def financetoolkit_get_info() -> dict:
    """Return FinanceToolkit integration info for discovery/registry."""
    info = {
        "name": "FinanceToolkit",
        "repo": "https://github.com/JerBouma/FinanceToolkit",
        "license": "MIT",
        "package": "financetoolkit",
        "available": _FINANCETOOLKIT_AVAILABLE,
        "load_error": _FINANCETOOLKIT_IMPORT_ERROR,
        "capabilities": [
            "is_financetoolkit_available",
            "financetoolkit_memory_add",
            "financetoolkit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_financetoolkit_available",
    "financetoolkit_memory_add",
    "financetoolkit_memory_search",
    "financetoolkit_get_info",
]

if _FINANCETOOLKIT_AVAILABLE:
    _logger.info("FinanceToolkit integration loaded")
else:
    _logger.debug("FinanceToolkit not available - no-op bridge")
