"""gin-vue-admin integration for OKTIMAS.

gin-vue-admin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/flipped-aurora/gin-vue-admin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GIN_VUE_ADMIN_URL',)
_GIN_VUE_ADMIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GIN_VUE_ADMIN_ENDPOINT = _val
        break
_GIN_VUE_ADMIN_AVAILABLE = bool(_GIN_VUE_ADMIN_ENDPOINT)
_GIN_VUE_ADMIN_IMPORT_ERROR = None if _GIN_VUE_ADMIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gin-vue-admin adapter"
)


_logger = logging.getLogger("oktimas.gin_vue_admin")


def is_gin_vue_admin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GIN_VUE_ADMIN_AVAILABLE


def gin_vue_admin_memory_add(text: str, namespace: str = "gin_vue_admin") -> str:
    """Store a note in the OKTIMAS memory layer under the gin-vue-admin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gin_vue_admin_memory_search(query: str, namespace: str = "gin_vue_admin", k: int = 3) -> list:
    """Search OKTIMAS memory for gin-vue-admin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gin_vue_admin_get_info() -> dict:
    """Return gin-vue-admin integration info for discovery/registry."""
    return {
        "name": "gin-vue-admin",
        "repo": "https://github.com/flipped-aurora/gin-vue-admin",
        "license": "unverified",
        "kind": "adapter",
        "available": _GIN_VUE_ADMIN_AVAILABLE,
        "load_error": _GIN_VUE_ADMIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gin_vue_admin_available",
            "gin_vue_admin_memory_add",
            "gin_vue_admin_memory_search",
        ],
    }


__all__ = [
    "is_gin_vue_admin_available",
    "gin_vue_admin_memory_add",
    "gin_vue_admin_memory_search",
    "gin_vue_admin_get_info",
]

if _GIN_VUE_ADMIN_AVAILABLE:
    _logger.info("gin-vue-admin adapter configured")
else:
    _logger.debug("gin-vue-admin adapter not configured")
