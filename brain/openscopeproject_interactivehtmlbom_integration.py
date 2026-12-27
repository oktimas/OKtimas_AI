"""openscopeproject/InteractiveHtmlBom integration for OKTIMAS.

openscopeproject/InteractiveHtmlBom (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openscopeproject/InteractiveHtmlBom

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_URL',)
_OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_ENDPOINT = _val
        break
_OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_AVAILABLE = bool(_OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_ENDPOINT)
_OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_IMPORT_ERROR = None if _OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openscopeproject/InteractiveHtmlBom adapter"
)


_logger = logging.getLogger("oktimas.openscopeproject_interactivehtmlbom")


def is_openscopeproject_interactivehtmlbom_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_AVAILABLE


def openscopeproject_interactivehtmlbom_memory_add(text: str, namespace: str = "openscopeproject_interactivehtmlbom") -> str:
    """Store a note in the OKTIMAS memory layer under the openscopeproject/InteractiveHtmlBom namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openscopeproject_interactivehtmlbom_memory_search(query: str, namespace: str = "openscopeproject_interactivehtmlbom", k: int = 3) -> list:
    """Search OKTIMAS memory for openscopeproject/InteractiveHtmlBom notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openscopeproject_interactivehtmlbom_get_info() -> dict:
    """Return openscopeproject/InteractiveHtmlBom integration info for discovery/registry."""
    return {
        "name": "openscopeproject/InteractiveHtmlBom",
        "repo": "https://github.com/openscopeproject/InteractiveHtmlBom",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_AVAILABLE,
        "load_error": _OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openscopeproject_interactivehtmlbom_available",
            "openscopeproject_interactivehtmlbom_memory_add",
            "openscopeproject_interactivehtmlbom_memory_search",
        ],
    }


__all__ = [
    "is_openscopeproject_interactivehtmlbom_available",
    "openscopeproject_interactivehtmlbom_memory_add",
    "openscopeproject_interactivehtmlbom_memory_search",
    "openscopeproject_interactivehtmlbom_get_info",
]

if _OPENSCOPEPROJECT_INTERACTIVEHTMLBOM_AVAILABLE:
    _logger.info("openscopeproject/InteractiveHtmlBom adapter configured")
else:
    _logger.debug("openscopeproject/InteractiveHtmlBom adapter not configured")
