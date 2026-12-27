"""civicrm/civicrm-wordpress integration for OKTIMAS.

civicrm/civicrm-wordpress (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/civicrm/civicrm-wordpress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CIVICRM_CIVICRM_WORDPRESS_URL',)
_CIVICRM_CIVICRM_WORDPRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CIVICRM_CIVICRM_WORDPRESS_ENDPOINT = _val
        break
_CIVICRM_CIVICRM_WORDPRESS_AVAILABLE = bool(_CIVICRM_CIVICRM_WORDPRESS_ENDPOINT)
_CIVICRM_CIVICRM_WORDPRESS_IMPORT_ERROR = None if _CIVICRM_CIVICRM_WORDPRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the civicrm/civicrm-wordpress adapter"
)


_logger = logging.getLogger("oktimas.civicrm_civicrm_wordpress")


def is_civicrm_civicrm_wordpress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CIVICRM_CIVICRM_WORDPRESS_AVAILABLE


def civicrm_civicrm_wordpress_memory_add(text: str, namespace: str = "civicrm_civicrm_wordpress") -> str:
    """Store a note in the OKTIMAS memory layer under the civicrm/civicrm-wordpress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def civicrm_civicrm_wordpress_memory_search(query: str, namespace: str = "civicrm_civicrm_wordpress", k: int = 3) -> list:
    """Search OKTIMAS memory for civicrm/civicrm-wordpress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def civicrm_civicrm_wordpress_get_info() -> dict:
    """Return civicrm/civicrm-wordpress integration info for discovery/registry."""
    return {
        "name": "civicrm/civicrm-wordpress",
        "repo": "https://github.com/civicrm/civicrm-wordpress",
        "license": "unverified",
        "kind": "adapter",
        "available": _CIVICRM_CIVICRM_WORDPRESS_AVAILABLE,
        "load_error": _CIVICRM_CIVICRM_WORDPRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_civicrm_civicrm_wordpress_available",
            "civicrm_civicrm_wordpress_memory_add",
            "civicrm_civicrm_wordpress_memory_search",
        ],
    }


__all__ = [
    "is_civicrm_civicrm_wordpress_available",
    "civicrm_civicrm_wordpress_memory_add",
    "civicrm_civicrm_wordpress_memory_search",
    "civicrm_civicrm_wordpress_get_info",
]

if _CIVICRM_CIVICRM_WORDPRESS_AVAILABLE:
    _logger.info("civicrm/civicrm-wordpress adapter configured")
else:
    _logger.debug("civicrm/civicrm-wordpress adapter not configured")
