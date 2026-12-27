"""sveltia/sveltia-cms integration for OKTIMAS.

sveltia/sveltia-cms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sveltia/sveltia-cms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SVELTIA_SVELTIA_CMS_URL',)
_SVELTIA_SVELTIA_CMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SVELTIA_SVELTIA_CMS_ENDPOINT = _val
        break
_SVELTIA_SVELTIA_CMS_AVAILABLE = bool(_SVELTIA_SVELTIA_CMS_ENDPOINT)
_SVELTIA_SVELTIA_CMS_IMPORT_ERROR = None if _SVELTIA_SVELTIA_CMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sveltia/sveltia-cms adapter"
)


_logger = logging.getLogger("oktimas.sveltia_sveltia_cms")


def is_sveltia_sveltia_cms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SVELTIA_SVELTIA_CMS_AVAILABLE


def sveltia_sveltia_cms_memory_add(text: str, namespace: str = "sveltia_sveltia_cms") -> str:
    """Store a note in the OKTIMAS memory layer under the sveltia/sveltia-cms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sveltia_sveltia_cms_memory_search(query: str, namespace: str = "sveltia_sveltia_cms", k: int = 3) -> list:
    """Search OKTIMAS memory for sveltia/sveltia-cms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sveltia_sveltia_cms_get_info() -> dict:
    """Return sveltia/sveltia-cms integration info for discovery/registry."""
    return {
        "name": "sveltia/sveltia-cms",
        "repo": "https://github.com/sveltia/sveltia-cms",
        "license": "unverified",
        "kind": "adapter",
        "available": _SVELTIA_SVELTIA_CMS_AVAILABLE,
        "load_error": _SVELTIA_SVELTIA_CMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sveltia_sveltia_cms_available",
            "sveltia_sveltia_cms_memory_add",
            "sveltia_sveltia_cms_memory_search",
        ],
    }


__all__ = [
    "is_sveltia_sveltia_cms_available",
    "sveltia_sveltia_cms_memory_add",
    "sveltia_sveltia_cms_memory_search",
    "sveltia_sveltia_cms_get_info",
]

if _SVELTIA_SVELTIA_CMS_AVAILABLE:
    _logger.info("sveltia/sveltia-cms adapter configured")
else:
    _logger.debug("sveltia/sveltia-cms adapter not configured")
