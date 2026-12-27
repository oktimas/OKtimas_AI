"""backtesting.py integration for OKTIMAS.

backtesting.py (unverified) [508] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kernc/backtesting.py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BACKTESTING_PY_URL',)
_BACKTESTING_PY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BACKTESTING_PY_ENDPOINT = _val
        break
_BACKTESTING_PY_AVAILABLE = bool(_BACKTESTING_PY_ENDPOINT)
_BACKTESTING_PY_IMPORT_ERROR = None if _BACKTESTING_PY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the backtesting.py adapter"
)


_logger = logging.getLogger("oktimas.backtesting_py")


def is_backtesting_py_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BACKTESTING_PY_AVAILABLE


def backtesting_py_memory_add(text: str, namespace: str = "backtesting_py") -> str:
    """Store a note in the OKTIMAS memory layer under the backtesting.py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def backtesting_py_memory_search(query: str, namespace: str = "backtesting_py", k: int = 3) -> list:
    """Search OKTIMAS memory for backtesting.py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def backtesting_py_get_info() -> dict:
    """Return backtesting.py integration info for discovery/registry."""
    return {
        "name": "backtesting.py",
        "repo": "https://github.com/kernc/backtesting.py",
        "license": "unverified",
        "kind": "adapter",
        "available": _BACKTESTING_PY_AVAILABLE,
        "load_error": _BACKTESTING_PY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_backtesting_py_available",
            "backtesting_py_memory_add",
            "backtesting_py_memory_search",
        ],
    }


__all__ = [
    "is_backtesting_py_available",
    "backtesting_py_memory_add",
    "backtesting_py_memory_search",
    "backtesting_py_get_info",
]

if _BACKTESTING_PY_AVAILABLE:
    _logger.info("backtesting.py adapter configured")
else:
    _logger.debug("backtesting.py adapter not configured")
