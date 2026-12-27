"""braintree/braintree_python integration for OKTIMAS.

braintree/braintree_python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/braintree/braintree_python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRAINTREE_BRAINTREE_PYTHON_URL',)
_BRAINTREE_BRAINTREE_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRAINTREE_BRAINTREE_PYTHON_ENDPOINT = _val
        break
_BRAINTREE_BRAINTREE_PYTHON_AVAILABLE = bool(_BRAINTREE_BRAINTREE_PYTHON_ENDPOINT)
_BRAINTREE_BRAINTREE_PYTHON_IMPORT_ERROR = None if _BRAINTREE_BRAINTREE_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the braintree/braintree_python adapter"
)


_logger = logging.getLogger("oktimas.braintree_braintree_python")


def is_braintree_braintree_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRAINTREE_BRAINTREE_PYTHON_AVAILABLE


def braintree_braintree_python_memory_add(text: str, namespace: str = "braintree_braintree_python") -> str:
    """Store a note in the OKTIMAS memory layer under the braintree/braintree_python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def braintree_braintree_python_memory_search(query: str, namespace: str = "braintree_braintree_python", k: int = 3) -> list:
    """Search OKTIMAS memory for braintree/braintree_python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def braintree_braintree_python_get_info() -> dict:
    """Return braintree/braintree_python integration info for discovery/registry."""
    return {
        "name": "braintree/braintree_python",
        "repo": "https://github.com/braintree/braintree_python",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRAINTREE_BRAINTREE_PYTHON_AVAILABLE,
        "load_error": _BRAINTREE_BRAINTREE_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_braintree_braintree_python_available",
            "braintree_braintree_python_memory_add",
            "braintree_braintree_python_memory_search",
        ],
    }


__all__ = [
    "is_braintree_braintree_python_available",
    "braintree_braintree_python_memory_add",
    "braintree_braintree_python_memory_search",
    "braintree_braintree_python_get_info",
]

if _BRAINTREE_BRAINTREE_PYTHON_AVAILABLE:
    _logger.info("braintree/braintree_python adapter configured")
else:
    _logger.debug("braintree/braintree_python adapter not configured")
