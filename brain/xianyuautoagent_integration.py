"""XianyuAutoAgent integration for OKTIMAS.

XianyuAutoAgent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shaxiu/xianyuautoagent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XIANYUAUTOAGENT_URL',)
_XIANYUAUTOAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XIANYUAUTOAGENT_ENDPOINT = _val
        break
_XIANYUAUTOAGENT_AVAILABLE = bool(_XIANYUAUTOAGENT_ENDPOINT)
_XIANYUAUTOAGENT_IMPORT_ERROR = None if _XIANYUAUTOAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the XianyuAutoAgent adapter"
)


_logger = logging.getLogger("oktimas.xianyuautoagent")


def is_xianyuautoagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XIANYUAUTOAGENT_AVAILABLE


def xianyuautoagent_memory_add(text: str, namespace: str = "xianyuautoagent") -> str:
    """Store a note in the OKTIMAS memory layer under the XianyuAutoAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xianyuautoagent_memory_search(query: str, namespace: str = "xianyuautoagent", k: int = 3) -> list:
    """Search OKTIMAS memory for XianyuAutoAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xianyuautoagent_get_info() -> dict:
    """Return XianyuAutoAgent integration info for discovery/registry."""
    return {
        "name": "XianyuAutoAgent",
        "repo": "https://github.com/shaxiu/xianyuautoagent",
        "license": "unverified",
        "kind": "adapter",
        "available": _XIANYUAUTOAGENT_AVAILABLE,
        "load_error": _XIANYUAUTOAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xianyuautoagent_available",
            "xianyuautoagent_memory_add",
            "xianyuautoagent_memory_search",
        ],
    }


__all__ = [
    "is_xianyuautoagent_available",
    "xianyuautoagent_memory_add",
    "xianyuautoagent_memory_search",
    "xianyuautoagent_get_info",
]

if _XIANYUAUTOAGENT_AVAILABLE:
    _logger.info("XianyuAutoAgent adapter configured")
else:
    _logger.debug("XianyuAutoAgent adapter not configured")
