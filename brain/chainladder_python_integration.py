"""chainladder-python integration for OKTIMAS.

chainladder-python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/casact/chainladder-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHAINLADDER_PYTHON_URL',)
_CHAINLADDER_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHAINLADDER_PYTHON_ENDPOINT = _val
        break
_CHAINLADDER_PYTHON_AVAILABLE = bool(_CHAINLADDER_PYTHON_ENDPOINT)
_CHAINLADDER_PYTHON_IMPORT_ERROR = None if _CHAINLADDER_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chainladder-python adapter"
)


_logger = logging.getLogger("oktimas.chainladder_python")


def is_chainladder_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHAINLADDER_PYTHON_AVAILABLE


def chainladder_python_memory_add(text: str, namespace: str = "chainladder_python") -> str:
    """Store a note in the OKTIMAS memory layer under the chainladder-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chainladder_python_memory_search(query: str, namespace: str = "chainladder_python", k: int = 3) -> list:
    """Search OKTIMAS memory for chainladder-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chainladder_python_get_info() -> dict:
    """Return chainladder-python integration info for discovery/registry."""
    return {
        "name": "chainladder-python",
        "repo": "https://github.com/casact/chainladder-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHAINLADDER_PYTHON_AVAILABLE,
        "load_error": _CHAINLADDER_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chainladder_python_available",
            "chainladder_python_memory_add",
            "chainladder_python_memory_search",
        ],
    }


__all__ = [
    "is_chainladder_python_available",
    "chainladder_python_memory_add",
    "chainladder_python_memory_search",
    "chainladder_python_get_info",
]

if _CHAINLADDER_PYTHON_AVAILABLE:
    _logger.info("chainladder-python adapter configured")
else:
    _logger.debug("chainladder-python adapter not configured")
