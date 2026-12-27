"""StaticJsCMS/static-cms integration for OKTIMAS.

StaticJsCMS/static-cms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/staticjscms/static-cms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STATICJSCMS_STATIC_CMS_URL',)
_STATICJSCMS_STATIC_CMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STATICJSCMS_STATIC_CMS_ENDPOINT = _val
        break
_STATICJSCMS_STATIC_CMS_AVAILABLE = bool(_STATICJSCMS_STATIC_CMS_ENDPOINT)
_STATICJSCMS_STATIC_CMS_IMPORT_ERROR = None if _STATICJSCMS_STATIC_CMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the StaticJsCMS/static-cms adapter"
)


_logger = logging.getLogger("oktimas.staticjscms_static_cms")


def is_staticjscms_static_cms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STATICJSCMS_STATIC_CMS_AVAILABLE


def staticjscms_static_cms_memory_add(text: str, namespace: str = "staticjscms_static_cms") -> str:
    """Store a note in the OKTIMAS memory layer under the StaticJsCMS/static-cms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def staticjscms_static_cms_memory_search(query: str, namespace: str = "staticjscms_static_cms", k: int = 3) -> list:
    """Search OKTIMAS memory for StaticJsCMS/static-cms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def staticjscms_static_cms_get_info() -> dict:
    """Return StaticJsCMS/static-cms integration info for discovery/registry."""
    return {
        "name": "StaticJsCMS/static-cms",
        "repo": "https://github.com/staticjscms/static-cms",
        "license": "unverified",
        "kind": "adapter",
        "available": _STATICJSCMS_STATIC_CMS_AVAILABLE,
        "load_error": _STATICJSCMS_STATIC_CMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_staticjscms_static_cms_available",
            "staticjscms_static_cms_memory_add",
            "staticjscms_static_cms_memory_search",
        ],
    }


__all__ = [
    "is_staticjscms_static_cms_available",
    "staticjscms_static_cms_memory_add",
    "staticjscms_static_cms_memory_search",
    "staticjscms_static_cms_get_info",
]

if _STATICJSCMS_STATIC_CMS_AVAILABLE:
    _logger.info("StaticJsCMS/static-cms adapter configured")
else:
    _logger.debug("StaticJsCMS/static-cms adapter not configured")
