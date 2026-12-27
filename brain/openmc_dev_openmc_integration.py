"""openmc-dev/openmc integration for OKTIMAS.

openmc-dev/openmc (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openmc-dev/openmc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMC_DEV_OPENMC_URL',)
_OPENMC_DEV_OPENMC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMC_DEV_OPENMC_ENDPOINT = _val
        break
_OPENMC_DEV_OPENMC_AVAILABLE = bool(_OPENMC_DEV_OPENMC_ENDPOINT)
_OPENMC_DEV_OPENMC_IMPORT_ERROR = None if _OPENMC_DEV_OPENMC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openmc-dev/openmc adapter"
)


_logger = logging.getLogger("oktimas.openmc_dev_openmc")


def is_openmc_dev_openmc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMC_DEV_OPENMC_AVAILABLE


def openmc_dev_openmc_memory_add(text: str, namespace: str = "openmc_dev_openmc") -> str:
    """Store a note in the OKTIMAS memory layer under the openmc-dev/openmc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmc_dev_openmc_memory_search(query: str, namespace: str = "openmc_dev_openmc", k: int = 3) -> list:
    """Search OKTIMAS memory for openmc-dev/openmc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmc_dev_openmc_get_info() -> dict:
    """Return openmc-dev/openmc integration info for discovery/registry."""
    return {
        "name": "openmc-dev/openmc",
        "repo": "https://github.com/openmc-dev/openmc",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENMC_DEV_OPENMC_AVAILABLE,
        "load_error": _OPENMC_DEV_OPENMC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmc_dev_openmc_available",
            "openmc_dev_openmc_memory_add",
            "openmc_dev_openmc_memory_search",
        ],
    }


__all__ = [
    "is_openmc_dev_openmc_available",
    "openmc_dev_openmc_memory_add",
    "openmc_dev_openmc_memory_search",
    "openmc_dev_openmc_get_info",
]

if _OPENMC_DEV_OPENMC_AVAILABLE:
    _logger.info("openmc-dev/openmc adapter configured")
else:
    _logger.debug("openmc-dev/openmc adapter not configured")
