"""misskey-dev/misskey integration for OKTIMAS.

misskey-dev/misskey (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/misskey-dev/misskey

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MISSKEY_DEV_MISSKEY_URL',)
_MISSKEY_DEV_MISSKEY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MISSKEY_DEV_MISSKEY_ENDPOINT = _val
        break
_MISSKEY_DEV_MISSKEY_AVAILABLE = bool(_MISSKEY_DEV_MISSKEY_ENDPOINT)
_MISSKEY_DEV_MISSKEY_IMPORT_ERROR = None if _MISSKEY_DEV_MISSKEY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the misskey-dev/misskey adapter"
)


_logger = logging.getLogger("oktimas.misskey_dev_misskey")


def is_misskey_dev_misskey_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MISSKEY_DEV_MISSKEY_AVAILABLE


def misskey_dev_misskey_memory_add(text: str, namespace: str = "misskey_dev_misskey") -> str:
    """Store a note in the OKTIMAS memory layer under the misskey-dev/misskey namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def misskey_dev_misskey_memory_search(query: str, namespace: str = "misskey_dev_misskey", k: int = 3) -> list:
    """Search OKTIMAS memory for misskey-dev/misskey notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def misskey_dev_misskey_get_info() -> dict:
    """Return misskey-dev/misskey integration info for discovery/registry."""
    return {
        "name": "misskey-dev/misskey",
        "repo": "https://github.com/misskey-dev/misskey",
        "license": "unverified",
        "kind": "adapter",
        "available": _MISSKEY_DEV_MISSKEY_AVAILABLE,
        "load_error": _MISSKEY_DEV_MISSKEY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_misskey_dev_misskey_available",
            "misskey_dev_misskey_memory_add",
            "misskey_dev_misskey_memory_search",
        ],
    }


__all__ = [
    "is_misskey_dev_misskey_available",
    "misskey_dev_misskey_memory_add",
    "misskey_dev_misskey_memory_search",
    "misskey_dev_misskey_get_info",
]

if _MISSKEY_DEV_MISSKEY_AVAILABLE:
    _logger.info("misskey-dev/misskey adapter configured")
else:
    _logger.debug("misskey-dev/misskey adapter not configured")
