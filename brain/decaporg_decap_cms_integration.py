"""decaporg/decap-cms integration for OKTIMAS.

decaporg/decap-cms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/decaporg/decap-cms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DECAPORG_DECAP_CMS_URL',)
_DECAPORG_DECAP_CMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DECAPORG_DECAP_CMS_ENDPOINT = _val
        break
_DECAPORG_DECAP_CMS_AVAILABLE = bool(_DECAPORG_DECAP_CMS_ENDPOINT)
_DECAPORG_DECAP_CMS_IMPORT_ERROR = None if _DECAPORG_DECAP_CMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the decaporg/decap-cms adapter"
)


_logger = logging.getLogger("oktimas.decaporg_decap_cms")


def is_decaporg_decap_cms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DECAPORG_DECAP_CMS_AVAILABLE


def decaporg_decap_cms_memory_add(text: str, namespace: str = "decaporg_decap_cms") -> str:
    """Store a note in the OKTIMAS memory layer under the decaporg/decap-cms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def decaporg_decap_cms_memory_search(query: str, namespace: str = "decaporg_decap_cms", k: int = 3) -> list:
    """Search OKTIMAS memory for decaporg/decap-cms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def decaporg_decap_cms_get_info() -> dict:
    """Return decaporg/decap-cms integration info for discovery/registry."""
    return {
        "name": "decaporg/decap-cms",
        "repo": "https://github.com/decaporg/decap-cms",
        "license": "unverified",
        "kind": "adapter",
        "available": _DECAPORG_DECAP_CMS_AVAILABLE,
        "load_error": _DECAPORG_DECAP_CMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_decaporg_decap_cms_available",
            "decaporg_decap_cms_memory_add",
            "decaporg_decap_cms_memory_search",
        ],
    }


__all__ = [
    "is_decaporg_decap_cms_available",
    "decaporg_decap_cms_memory_add",
    "decaporg_decap_cms_memory_search",
    "decaporg_decap_cms_get_info",
]

if _DECAPORG_DECAP_CMS_AVAILABLE:
    _logger.info("decaporg/decap-cms adapter configured")
else:
    _logger.debug("decaporg/decap-cms adapter not configured")
