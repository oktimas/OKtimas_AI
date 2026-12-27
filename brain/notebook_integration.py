"""jupyter-notebook integration for OKTIMAS.

jupyter-notebook (BSD License) [1430] — optional Python package bridge with OKTIMAS memory.
https://github.com/jupyter/notebook

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NOTEBOOK_AVAILABLE = False
_NOTEBOOK_IMPORT_ERROR = None
try:
    import notebook  # type: ignore
    _NOTEBOOK_AVAILABLE = True
    _NOTEBOOK_IMPORT_ERROR = None
except BaseException as exc:
    _NOTEBOOK_AVAILABLE = False
    _NOTEBOOK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.notebook")
_ENV_REQUIRED = ()


def is_notebook_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NOTEBOOK_AVAILABLE


def notebook_memory_add(text: str, namespace: str = "notebook") -> str:
    """Store a note in the OKTIMAS memory layer under the jupyter-notebook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def notebook_memory_search(query: str, namespace: str = "notebook", k: int = 3) -> list:
    """Search OKTIMAS memory for jupyter-notebook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def notebook_get_info() -> dict:
    """Return jupyter-notebook integration info for discovery/registry."""
    info = {
        "name": "jupyter-notebook",
        "repo": "https://github.com/jupyter/notebook",
        "license": "BSD License",
        "package": "notebook",
        "available": _NOTEBOOK_AVAILABLE,
        "load_error": _NOTEBOOK_IMPORT_ERROR,
        "capabilities": [
            "is_notebook_available",
            "notebook_memory_add",
            "notebook_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_notebook_available",
    "notebook_memory_add",
    "notebook_memory_search",
    "notebook_get_info",
]

if _NOTEBOOK_AVAILABLE:
    _logger.info("jupyter-notebook integration loaded")
else:
    _logger.debug("jupyter-notebook not available - no-op bridge")
