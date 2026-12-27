"""coze-studio integration for OKTIMAS.

coze-studio (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coze-dev/coze-studio

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COZE_DEV_COZE_STUDIO_URL',)
_COZE_DEV_COZE_STUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COZE_DEV_COZE_STUDIO_ENDPOINT = _val
        break
_COZE_DEV_COZE_STUDIO_AVAILABLE = bool(_COZE_DEV_COZE_STUDIO_ENDPOINT)
_COZE_DEV_COZE_STUDIO_IMPORT_ERROR = None if _COZE_DEV_COZE_STUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the coze-studio adapter"
)


_logger = logging.getLogger("oktimas.coze_dev_coze_studio")


def is_coze_dev_coze_studio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COZE_DEV_COZE_STUDIO_AVAILABLE


def coze_dev_coze_studio_memory_add(text: str, namespace: str = "coze_dev_coze_studio") -> str:
    """Store a note in the OKTIMAS memory layer under the coze-studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coze_dev_coze_studio_memory_search(query: str, namespace: str = "coze_dev_coze_studio", k: int = 3) -> list:
    """Search OKTIMAS memory for coze-studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coze_dev_coze_studio_get_info() -> dict:
    """Return coze-studio integration info for discovery/registry."""
    return {
        "name": "coze-studio",
        "repo": "https://github.com/coze-dev/coze-studio",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _COZE_DEV_COZE_STUDIO_AVAILABLE,
        "load_error": _COZE_DEV_COZE_STUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coze_dev_coze_studio_available",
            "coze_dev_coze_studio_memory_add",
            "coze_dev_coze_studio_memory_search",
        ],
    }


__all__ = [
    "is_coze_dev_coze_studio_available",
    "coze_dev_coze_studio_memory_add",
    "coze_dev_coze_studio_memory_search",
    "coze_dev_coze_studio_get_info",
]

if _COZE_DEV_COZE_STUDIO_AVAILABLE:
    _logger.info("coze-studio adapter configured")
else:
    _logger.debug("coze-studio adapter not configured")
