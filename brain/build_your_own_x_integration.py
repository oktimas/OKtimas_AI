"""build-your-own-x integration for OKTIMAS.

build-your-own-x (unverified) [640] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/codecrafters-io/build-your-own-x

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BUILD_YOUR_OWN_X_URL',)
_BUILD_YOUR_OWN_X_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BUILD_YOUR_OWN_X_ENDPOINT = _val
        break
_BUILD_YOUR_OWN_X_AVAILABLE = bool(_BUILD_YOUR_OWN_X_ENDPOINT)
_BUILD_YOUR_OWN_X_IMPORT_ERROR = None if _BUILD_YOUR_OWN_X_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the build-your-own-x adapter"
)


_logger = logging.getLogger("oktimas.build_your_own_x")


def is_build_your_own_x_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BUILD_YOUR_OWN_X_AVAILABLE


def build_your_own_x_memory_add(text: str, namespace: str = "build_your_own_x") -> str:
    """Store a note in the OKTIMAS memory layer under the build-your-own-x namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def build_your_own_x_memory_search(query: str, namespace: str = "build_your_own_x", k: int = 3) -> list:
    """Search OKTIMAS memory for build-your-own-x notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def build_your_own_x_get_info() -> dict:
    """Return build-your-own-x integration info for discovery/registry."""
    return {
        "name": "build-your-own-x",
        "repo": "https://github.com/codecrafters-io/build-your-own-x",
        "license": "unverified",
        "kind": "adapter",
        "available": _BUILD_YOUR_OWN_X_AVAILABLE,
        "load_error": _BUILD_YOUR_OWN_X_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_build_your_own_x_available",
            "build_your_own_x_memory_add",
            "build_your_own_x_memory_search",
        ],
    }


__all__ = [
    "is_build_your_own_x_available",
    "build_your_own_x_memory_add",
    "build_your_own_x_memory_search",
    "build_your_own_x_get_info",
]

if _BUILD_YOUR_OWN_X_AVAILABLE:
    _logger.info("build-your-own-x adapter configured")
else:
    _logger.debug("build-your-own-x adapter not configured")
