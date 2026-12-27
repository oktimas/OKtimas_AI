"""pandas-dev/pandas integration for OKTIMAS.

pandas-dev/pandas (unverified) [1132] — optional Python package bridge with OKTIMAS memory.
https://github.com/pandas-dev/pandas

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PANDAS_2_AVAILABLE = False
_PANDAS_2_IMPORT_ERROR = None
try:
    import pandas  # type: ignore
    _PANDAS_2_AVAILABLE = True
    _PANDAS_2_IMPORT_ERROR = None
except BaseException as exc:
    _PANDAS_2_AVAILABLE = False
    _PANDAS_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pandas_2")
_ENV_REQUIRED = ()


def is_pandas_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PANDAS_2_AVAILABLE


def pandas_2_memory_add(text: str, namespace: str = "pandas_2") -> str:
    """Store a note in the OKTIMAS memory layer under the pandas-dev/pandas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pandas_2_memory_search(query: str, namespace: str = "pandas_2", k: int = 3) -> list:
    """Search OKTIMAS memory for pandas-dev/pandas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pandas_2_get_info() -> dict:
    """Return pandas-dev/pandas integration info for discovery/registry."""
    info = {
        "name": "pandas-dev/pandas",
        "repo": "https://github.com/pandas-dev/pandas",
        "license": "unverified",
        "package": "pandas",
        "available": _PANDAS_2_AVAILABLE,
        "load_error": _PANDAS_2_IMPORT_ERROR,
        "capabilities": [
            "is_pandas_2_available",
            "pandas_2_memory_add",
            "pandas_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pandas_2_available",
    "pandas_2_memory_add",
    "pandas_2_memory_search",
    "pandas_2_get_info",
]

if _PANDAS_2_AVAILABLE:
    _logger.info("pandas-dev/pandas integration loaded")
else:
    _logger.debug("pandas-dev/pandas not available - no-op bridge")
