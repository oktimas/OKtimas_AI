"""PyPortfolioOpt integration for OKTIMAS.

Mean-variance, Black-Litterman and HRP optimisers.
https://github.com/robertmartin8/PyPortfolioOpt

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYPORTFOLIOOPT_AVAILABLE = False
_PYPORTFOLIOOPT_IMPORT_ERROR = None
try:
    import pypfopt  # type: ignore
    _PYPORTFOLIOOPT_AVAILABLE = True
    _PYPORTFOLIOOPT_IMPORT_ERROR = None
except Exception as exc:
    _PYPORTFOLIOOPT_AVAILABLE = False
    _PYPORTFOLIOOPT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyportfolioopt")
_ENV_REQUIRED = ()


def is_pyportfolioopt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYPORTFOLIOOPT_AVAILABLE


def pyportfolioopt_memory_add(text: str, namespace: str = "pyportfolioopt") -> str:
    """Store a note in the OKTIMAS memory layer under the PyPortfolioOpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyportfolioopt_memory_search(query: str, namespace: str = "pyportfolioopt", k: int = 3) -> list:
    """Search OKTIMAS memory for PyPortfolioOpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyportfolioopt_get_info() -> dict:
    """Return PyPortfolioOpt integration info for discovery/registry."""
    info = {
        "name": "PyPortfolioOpt",
        "repo": "https://github.com/robertmartin8/PyPortfolioOpt",
        "license": "MIT",
        "package": "PyPortfolioOpt",
        "available": _PYPORTFOLIOOPT_AVAILABLE,
        "load_error": _PYPORTFOLIOOPT_IMPORT_ERROR,
        "capabilities": [
            "is_pyportfolioopt_available",
            "pyportfolioopt_memory_add",
            "pyportfolioopt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyportfolioopt_available",
    "pyportfolioopt_memory_add",
    "pyportfolioopt_memory_search",
    "pyportfolioopt_get_info",
]

if _PYPORTFOLIOOPT_AVAILABLE:
    _logger.info("PyPortfolioOpt integration loaded")
else:
    _logger.debug("PyPortfolioOpt not available - no-op bridge")
