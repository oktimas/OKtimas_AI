"""talmolab/sleap integration for OKTIMAS.

talmolab/sleap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/talmolab/sleap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TALMOLAB_SLEAP_URL',)
_TALMOLAB_SLEAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TALMOLAB_SLEAP_ENDPOINT = _val
        break
_TALMOLAB_SLEAP_AVAILABLE = bool(_TALMOLAB_SLEAP_ENDPOINT)
_TALMOLAB_SLEAP_IMPORT_ERROR = None if _TALMOLAB_SLEAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the talmolab/sleap adapter"
)


_logger = logging.getLogger("oktimas.talmolab_sleap")


def is_talmolab_sleap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TALMOLAB_SLEAP_AVAILABLE


def talmolab_sleap_memory_add(text: str, namespace: str = "talmolab_sleap") -> str:
    """Store a note in the OKTIMAS memory layer under the talmolab/sleap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def talmolab_sleap_memory_search(query: str, namespace: str = "talmolab_sleap", k: int = 3) -> list:
    """Search OKTIMAS memory for talmolab/sleap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def talmolab_sleap_get_info() -> dict:
    """Return talmolab/sleap integration info for discovery/registry."""
    return {
        "name": "talmolab/sleap",
        "repo": "https://github.com/talmolab/sleap",
        "license": "unverified",
        "kind": "adapter",
        "available": _TALMOLAB_SLEAP_AVAILABLE,
        "load_error": _TALMOLAB_SLEAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_talmolab_sleap_available",
            "talmolab_sleap_memory_add",
            "talmolab_sleap_memory_search",
        ],
    }


__all__ = [
    "is_talmolab_sleap_available",
    "talmolab_sleap_memory_add",
    "talmolab_sleap_memory_search",
    "talmolab_sleap_get_info",
]

if _TALMOLAB_SLEAP_AVAILABLE:
    _logger.info("talmolab/sleap adapter configured")
else:
    _logger.debug("talmolab/sleap adapter not configured")
