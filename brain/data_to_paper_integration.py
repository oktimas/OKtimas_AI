"""data to paper integration for OKTIMAS.

data to paper (MIT) [79] — optional Python package bridge with OKTIMAS memory.
https://github.com/Technion-Kishony-lab/data-to-paper

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DATA_TO_PAPER_AVAILABLE = False
_DATA_TO_PAPER_IMPORT_ERROR = None
try:
    import data_to_paper  # type: ignore
    _DATA_TO_PAPER_AVAILABLE = True
    _DATA_TO_PAPER_IMPORT_ERROR = None
except BaseException as exc:
    _DATA_TO_PAPER_AVAILABLE = False
    _DATA_TO_PAPER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.data_to_paper")
_ENV_REQUIRED = ('DATA_TO_PAPER_URL',)


def is_data_to_paper_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DATA_TO_PAPER_AVAILABLE


def data_to_paper_memory_add(text: str, namespace: str = "data_to_paper") -> str:
    """Store a note in the OKTIMAS memory layer under the data to paper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def data_to_paper_memory_search(query: str, namespace: str = "data_to_paper", k: int = 3) -> list:
    """Search OKTIMAS memory for data to paper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def data_to_paper_get_info() -> dict:
    """Return data to paper integration info for discovery/registry."""
    info = {
        "name": "data to paper",
        "repo": "https://github.com/Technion-Kishony-lab/data-to-paper",
        "license": "MIT",
        "package": "data-to-paper",
        "available": _DATA_TO_PAPER_AVAILABLE,
        "load_error": _DATA_TO_PAPER_IMPORT_ERROR,
        "capabilities": [
            "is_data_to_paper_available",
            "data_to_paper_memory_add",
            "data_to_paper_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_data_to_paper_available",
    "data_to_paper_memory_add",
    "data_to_paper_memory_search",
    "data_to_paper_get_info",
]

if _DATA_TO_PAPER_AVAILABLE:
    _logger.info("data to paper integration loaded")
else:
    _logger.debug("data to paper not available - no-op bridge")
