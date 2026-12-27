"""netlify/netlify-cms integration for OKTIMAS.

netlify/netlify-cms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/netlify/netlify-cms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NETLIFY_NETLIFY_CMS_URL',)
_NETLIFY_NETLIFY_CMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETLIFY_NETLIFY_CMS_ENDPOINT = _val
        break
_NETLIFY_NETLIFY_CMS_AVAILABLE = bool(_NETLIFY_NETLIFY_CMS_ENDPOINT)
_NETLIFY_NETLIFY_CMS_IMPORT_ERROR = None if _NETLIFY_NETLIFY_CMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the netlify/netlify-cms adapter"
)


_logger = logging.getLogger("oktimas.netlify_netlify_cms")


def is_netlify_netlify_cms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETLIFY_NETLIFY_CMS_AVAILABLE


def netlify_netlify_cms_memory_add(text: str, namespace: str = "netlify_netlify_cms") -> str:
    """Store a note in the OKTIMAS memory layer under the netlify/netlify-cms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netlify_netlify_cms_memory_search(query: str, namespace: str = "netlify_netlify_cms", k: int = 3) -> list:
    """Search OKTIMAS memory for netlify/netlify-cms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netlify_netlify_cms_get_info() -> dict:
    """Return netlify/netlify-cms integration info for discovery/registry."""
    return {
        "name": "netlify/netlify-cms",
        "repo": "https://github.com/netlify/netlify-cms",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETLIFY_NETLIFY_CMS_AVAILABLE,
        "load_error": _NETLIFY_NETLIFY_CMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_netlify_netlify_cms_available",
            "netlify_netlify_cms_memory_add",
            "netlify_netlify_cms_memory_search",
        ],
    }


__all__ = [
    "is_netlify_netlify_cms_available",
    "netlify_netlify_cms_memory_add",
    "netlify_netlify_cms_memory_search",
    "netlify_netlify_cms_get_info",
]

if _NETLIFY_NETLIFY_CMS_AVAILABLE:
    _logger.info("netlify/netlify-cms adapter configured")
else:
    _logger.debug("netlify/netlify-cms adapter not configured")
