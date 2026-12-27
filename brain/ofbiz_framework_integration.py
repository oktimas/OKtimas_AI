"""Apache OFBiz integration for OKTIMAS.

Apache OFBiz (unverified) [569] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/ofbiz-framework

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OFBIZ_FRAMEWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OFBIZ_FRAMEWORK_ENDPOINT = _val
        break
_OFBIZ_FRAMEWORK_AVAILABLE = bool(_OFBIZ_FRAMEWORK_ENDPOINT)
_OFBIZ_FRAMEWORK_IMPORT_ERROR = None if _OFBIZ_FRAMEWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache OFBiz adapter"
)


_logger = logging.getLogger("oktimas.ofbiz_framework")


def is_ofbiz_framework_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OFBIZ_FRAMEWORK_AVAILABLE


def ofbiz_framework_memory_add(text: str, namespace: str = "ofbiz_framework") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache OFBiz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ofbiz_framework_memory_search(query: str, namespace: str = "ofbiz_framework", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache OFBiz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ofbiz_framework_get_info() -> dict:
    """Return Apache OFBiz integration info for discovery/registry."""
    return {
        "name": "Apache OFBiz",
        "repo": "https://github.com/apache/ofbiz-framework",
        "license": "unverified",
        "kind": "adapter",
        "available": _OFBIZ_FRAMEWORK_AVAILABLE,
        "load_error": _OFBIZ_FRAMEWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ofbiz_framework_available",
            "ofbiz_framework_memory_add",
            "ofbiz_framework_memory_search",
        ],
    }


__all__ = [
    "is_ofbiz_framework_available",
    "ofbiz_framework_memory_add",
    "ofbiz_framework_memory_search",
    "ofbiz_framework_get_info",
]

if _OFBIZ_FRAMEWORK_AVAILABLE:
    _logger.info("Apache OFBiz adapter configured")
else:
    _logger.debug("Apache OFBiz adapter not configured")
