"""0security integration for OKTIMAS.

0security (Apache-2.0) [9] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/0sec-labs/0security

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REPO_0SECURITY_URL',)
_REPO_0SECURITY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REPO_0SECURITY_ENDPOINT = _val
        break
_REPO_0SECURITY_AVAILABLE = bool(_REPO_0SECURITY_ENDPOINT)
_REPO_0SECURITY_IMPORT_ERROR = None if _REPO_0SECURITY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 0security adapter"
)


_logger = logging.getLogger("oktimas.repo_0security")


def is_repo_0security_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REPO_0SECURITY_AVAILABLE


def repo_0security_memory_add(text: str, namespace: str = "repo_0security") -> str:
    """Store a note in the OKTIMAS memory layer under the 0security namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def repo_0security_memory_search(query: str, namespace: str = "repo_0security", k: int = 3) -> list:
    """Search OKTIMAS memory for 0security notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def repo_0security_get_info() -> dict:
    """Return 0security integration info for discovery/registry."""
    return {
        "name": "0security",
        "repo": "https://github.com/0sec-labs/0security",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _REPO_0SECURITY_AVAILABLE,
        "load_error": _REPO_0SECURITY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_repo_0security_available",
            "repo_0security_memory_add",
            "repo_0security_memory_search",
        ],
    }


__all__ = [
    "is_repo_0security_available",
    "repo_0security_memory_add",
    "repo_0security_memory_search",
    "repo_0security_get_info",
]

if _REPO_0SECURITY_AVAILABLE:
    _logger.info("0security adapter configured")
else:
    _logger.debug("0security adapter not configured")
