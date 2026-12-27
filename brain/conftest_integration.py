"""conftest integration for OKTIMAS.

conftest (unverified) [1576] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-policy-agent/conftest

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CONFTEST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONFTEST_ENDPOINT = _val
        break
_CONFTEST_AVAILABLE = bool(_CONFTEST_ENDPOINT)
_CONFTEST_IMPORT_ERROR = None if _CONFTEST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the conftest adapter"
)


_logger = logging.getLogger("oktimas.conftest")


def is_conftest_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONFTEST_AVAILABLE


def conftest_memory_add(text: str, namespace: str = "conftest") -> str:
    """Store a note in the OKTIMAS memory layer under the conftest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def conftest_memory_search(query: str, namespace: str = "conftest", k: int = 3) -> list:
    """Search OKTIMAS memory for conftest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def conftest_get_info() -> dict:
    """Return conftest integration info for discovery/registry."""
    return {
        "name": "conftest",
        "repo": "https://github.com/open-policy-agent/conftest",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONFTEST_AVAILABLE,
        "load_error": _CONFTEST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_conftest_available",
            "conftest_memory_add",
            "conftest_memory_search",
        ],
    }


__all__ = [
    "is_conftest_available",
    "conftest_memory_add",
    "conftest_memory_search",
    "conftest_get_info",
]

if _CONFTEST_AVAILABLE:
    _logger.info("conftest adapter configured")
else:
    _logger.debug("conftest adapter not configured")
