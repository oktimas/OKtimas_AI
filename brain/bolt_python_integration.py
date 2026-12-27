"""slack-bolt-py integration for OKTIMAS.

slack-bolt-py (MIT) [1513] — optional Python package bridge with OKTIMAS memory.
https://github.com/slackapi/bolt-python

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BOLT_PYTHON_AVAILABLE = False
_BOLT_PYTHON_IMPORT_ERROR = None
try:
    import slack_bolt  # type: ignore
    _BOLT_PYTHON_AVAILABLE = True
    _BOLT_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _BOLT_PYTHON_AVAILABLE = False
    _BOLT_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.bolt_python")
_ENV_REQUIRED = ()


def is_bolt_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BOLT_PYTHON_AVAILABLE


def bolt_python_memory_add(text: str, namespace: str = "bolt_python") -> str:
    """Store a note in the OKTIMAS memory layer under the slack-bolt-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bolt_python_memory_search(query: str, namespace: str = "bolt_python", k: int = 3) -> list:
    """Search OKTIMAS memory for slack-bolt-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bolt_python_get_info() -> dict:
    """Return slack-bolt-py integration info for discovery/registry."""
    info = {
        "name": "slack-bolt-py",
        "repo": "https://github.com/slackapi/bolt-python",
        "license": "MIT",
        "package": "slack-bolt",
        "available": _BOLT_PYTHON_AVAILABLE,
        "load_error": _BOLT_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_bolt_python_available",
            "bolt_python_memory_add",
            "bolt_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_bolt_python_available",
    "bolt_python_memory_add",
    "bolt_python_memory_search",
    "bolt_python_get_info",
]

if _BOLT_PYTHON_AVAILABLE:
    _logger.info("slack-bolt-py integration loaded")
else:
    _logger.debug("slack-bolt-py not available - no-op bridge")
