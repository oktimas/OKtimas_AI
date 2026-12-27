"""pandas-datareader integration for OKTIMAS.

pandas-datareader (unverified) [597] — optional Python package bridge with OKTIMAS memory.
https://github.com/pydata/pandas-datareader

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PANDAS_DATAREADER_AVAILABLE = False
_PANDAS_DATAREADER_IMPORT_ERROR = None
try:
    import pandas_datareader  # type: ignore
    _PANDAS_DATAREADER_AVAILABLE = True
    _PANDAS_DATAREADER_IMPORT_ERROR = None
except BaseException as exc:
    _PANDAS_DATAREADER_AVAILABLE = False
    _PANDAS_DATAREADER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pandas_datareader")
_ENV_REQUIRED = ()


def is_pandas_datareader_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PANDAS_DATAREADER_AVAILABLE


def pandas_datareader_memory_add(text: str, namespace: str = "pandas_datareader") -> str:
    """Store a note in the OKTIMAS memory layer under the pandas-datareader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pandas_datareader_memory_search(query: str, namespace: str = "pandas_datareader", k: int = 3) -> list:
    """Search OKTIMAS memory for pandas-datareader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pandas_datareader_get_info() -> dict:
    """Return pandas-datareader integration info for discovery/registry."""
    info = {
        "name": "pandas-datareader",
        "repo": "https://github.com/pydata/pandas-datareader",
        "license": "unverified",
        "package": "pandas-datareader",
        "available": _PANDAS_DATAREADER_AVAILABLE,
        "load_error": _PANDAS_DATAREADER_IMPORT_ERROR,
        "capabilities": [
            "is_pandas_datareader_available",
            "pandas_datareader_memory_add",
            "pandas_datareader_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pandas_datareader_available",
    "pandas_datareader_memory_add",
    "pandas_datareader_memory_search",
    "pandas_datareader_get_info",
]

if _PANDAS_DATAREADER_AVAILABLE:
    _logger.info("pandas-datareader integration loaded")
else:
    _logger.debug("pandas-datareader not available - no-op bridge")
