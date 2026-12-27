"""pandas-ta integration for OKTIMAS.

pandas-ta (unverified) [586] — optional Python package bridge with OKTIMAS memory.
https://github.com/twopirllc/pandas-ta

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PANDAS_TA_AVAILABLE = False
_PANDAS_TA_IMPORT_ERROR = None
try:
    import pandas_ta  # type: ignore
    _PANDAS_TA_AVAILABLE = True
    _PANDAS_TA_IMPORT_ERROR = None
except BaseException as exc:
    _PANDAS_TA_AVAILABLE = False
    _PANDAS_TA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pandas_ta")
_ENV_REQUIRED = ()


def is_pandas_ta_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PANDAS_TA_AVAILABLE


def pandas_ta_memory_add(text: str, namespace: str = "pandas_ta") -> str:
    """Store a note in the OKTIMAS memory layer under the pandas-ta namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pandas_ta_memory_search(query: str, namespace: str = "pandas_ta", k: int = 3) -> list:
    """Search OKTIMAS memory for pandas-ta notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pandas_ta_get_info() -> dict:
    """Return pandas-ta integration info for discovery/registry."""
    info = {
        "name": "pandas-ta",
        "repo": "https://github.com/twopirllc/pandas-ta",
        "license": "unverified",
        "package": "pandas-ta",
        "available": _PANDAS_TA_AVAILABLE,
        "load_error": _PANDAS_TA_IMPORT_ERROR,
        "capabilities": [
            "is_pandas_ta_available",
            "pandas_ta_memory_add",
            "pandas_ta_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pandas_ta_available",
    "pandas_ta_memory_add",
    "pandas_ta_memory_search",
    "pandas_ta_get_info",
]

if _PANDAS_TA_AVAILABLE:
    _logger.info("pandas-ta integration loaded")
else:
    _logger.debug("pandas-ta not available - no-op bridge")
