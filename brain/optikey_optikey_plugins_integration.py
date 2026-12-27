"""OptiKey/optikey-plugins integration for OKTIMAS.

OptiKey/optikey-plugins (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OptiKey/optikey-plugins

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPTIKEY_OPTIKEY_PLUGINS_URL',)
_OPTIKEY_OPTIKEY_PLUGINS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPTIKEY_OPTIKEY_PLUGINS_ENDPOINT = _val
        break
_OPTIKEY_OPTIKEY_PLUGINS_AVAILABLE = bool(_OPTIKEY_OPTIKEY_PLUGINS_ENDPOINT)
_OPTIKEY_OPTIKEY_PLUGINS_IMPORT_ERROR = None if _OPTIKEY_OPTIKEY_PLUGINS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OptiKey/optikey-plugins adapter"
)


_logger = logging.getLogger("oktimas.optikey_optikey_plugins")


def is_optikey_optikey_plugins_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPTIKEY_OPTIKEY_PLUGINS_AVAILABLE


def optikey_optikey_plugins_memory_add(text: str, namespace: str = "optikey_optikey_plugins") -> str:
    """Store a note in the OKTIMAS memory layer under the OptiKey/optikey-plugins namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def optikey_optikey_plugins_memory_search(query: str, namespace: str = "optikey_optikey_plugins", k: int = 3) -> list:
    """Search OKTIMAS memory for OptiKey/optikey-plugins notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def optikey_optikey_plugins_get_info() -> dict:
    """Return OptiKey/optikey-plugins integration info for discovery/registry."""
    return {
        "name": "OptiKey/optikey-plugins",
        "repo": "https://github.com/OptiKey/optikey-plugins",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPTIKEY_OPTIKEY_PLUGINS_AVAILABLE,
        "load_error": _OPTIKEY_OPTIKEY_PLUGINS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_optikey_optikey_plugins_available",
            "optikey_optikey_plugins_memory_add",
            "optikey_optikey_plugins_memory_search",
        ],
    }


__all__ = [
    "is_optikey_optikey_plugins_available",
    "optikey_optikey_plugins_memory_add",
    "optikey_optikey_plugins_memory_search",
    "optikey_optikey_plugins_get_info",
]

if _OPTIKEY_OPTIKEY_PLUGINS_AVAILABLE:
    _logger.info("OptiKey/optikey-plugins adapter configured")
else:
    _logger.debug("OptiKey/optikey-plugins adapter not configured")
