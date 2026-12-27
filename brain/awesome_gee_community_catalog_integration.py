"""samapriya/awesome-gee-community-catalog integration for OKTIMAS.

samapriya/awesome-gee-community-catalog (unverified) [1281] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samapriya/awesome-gee-community-catalog

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AWESOME_GEE_COMMUNITY_CATALOG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_GEE_COMMUNITY_CATALOG_ENDPOINT = _val
        break
_AWESOME_GEE_COMMUNITY_CATALOG_AVAILABLE = bool(_AWESOME_GEE_COMMUNITY_CATALOG_ENDPOINT)
_AWESOME_GEE_COMMUNITY_CATALOG_IMPORT_ERROR = None if _AWESOME_GEE_COMMUNITY_CATALOG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the samapriya/awesome-gee-community-catalog adapter"
)


_logger = logging.getLogger("oktimas.awesome_gee_community_catalog")


def is_awesome_gee_community_catalog_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_GEE_COMMUNITY_CATALOG_AVAILABLE


def awesome_gee_community_catalog_memory_add(text: str, namespace: str = "awesome_gee_community_catalog") -> str:
    """Store a note in the OKTIMAS memory layer under the samapriya/awesome-gee-community-catalog namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_gee_community_catalog_memory_search(query: str, namespace: str = "awesome_gee_community_catalog", k: int = 3) -> list:
    """Search OKTIMAS memory for samapriya/awesome-gee-community-catalog notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_gee_community_catalog_get_info() -> dict:
    """Return samapriya/awesome-gee-community-catalog integration info for discovery/registry."""
    return {
        "name": "samapriya/awesome-gee-community-catalog",
        "repo": "https://github.com/samapriya/awesome-gee-community-catalog",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_GEE_COMMUNITY_CATALOG_AVAILABLE,
        "load_error": _AWESOME_GEE_COMMUNITY_CATALOG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_gee_community_catalog_available",
            "awesome_gee_community_catalog_memory_add",
            "awesome_gee_community_catalog_memory_search",
        ],
    }


__all__ = [
    "is_awesome_gee_community_catalog_available",
    "awesome_gee_community_catalog_memory_add",
    "awesome_gee_community_catalog_memory_search",
    "awesome_gee_community_catalog_get_info",
]

if _AWESOME_GEE_COMMUNITY_CATALOG_AVAILABLE:
    _logger.info("samapriya/awesome-gee-community-catalog adapter configured")
else:
    _logger.debug("samapriya/awesome-gee-community-catalog adapter not configured")
