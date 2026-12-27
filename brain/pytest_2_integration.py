"""pytest integration for OKTIMAS.

pytest (unverified) [1176] — optional Python package bridge with OKTIMAS memory.
https://github.com/pytest-dev/pytest

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYTEST_2_AVAILABLE = False
_PYTEST_2_IMPORT_ERROR = None
try:
    import pytest  # type: ignore
    _PYTEST_2_AVAILABLE = True
    _PYTEST_2_IMPORT_ERROR = None
except BaseException as exc:
    _PYTEST_2_AVAILABLE = False
    _PYTEST_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pytest_2")
_ENV_REQUIRED = ()


def is_pytest_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYTEST_2_AVAILABLE


def pytest_2_memory_add(text: str, namespace: str = "pytest_2") -> str:
    """Store a note in the OKTIMAS memory layer under the pytest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytest_2_memory_search(query: str, namespace: str = "pytest_2", k: int = 3) -> list:
    """Search OKTIMAS memory for pytest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytest_2_get_info() -> dict:
    """Return pytest integration info for discovery/registry."""
    info = {
        "name": "pytest",
        "repo": "https://github.com/pytest-dev/pytest",
        "license": "unverified",
        "package": "pytest",
        "available": _PYTEST_2_AVAILABLE,
        "load_error": _PYTEST_2_IMPORT_ERROR,
        "capabilities": [
            "is_pytest_2_available",
            "pytest_2_memory_add",
            "pytest_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pytest_2_available",
    "pytest_2_memory_add",
    "pytest_2_memory_search",
    "pytest_2_get_info",
]

if _PYTEST_2_AVAILABLE:
    _logger.info("pytest integration loaded")
else:
    _logger.debug("pytest not available - no-op bridge")
