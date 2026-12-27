"""awesome-openclaw-usecases-zh integration for OKTIMAS.

awesome-openclaw-usecases-zh (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AlexAnys/awesome-openclaw-usecases-zh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_OPENCLAW_USECASES_ZH_URL',)
_AWESOME_OPENCLAW_USECASES_ZH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_OPENCLAW_USECASES_ZH_ENDPOINT = _val
        break
_AWESOME_OPENCLAW_USECASES_ZH_AVAILABLE = bool(_AWESOME_OPENCLAW_USECASES_ZH_ENDPOINT)
_AWESOME_OPENCLAW_USECASES_ZH_IMPORT_ERROR = None if _AWESOME_OPENCLAW_USECASES_ZH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-openclaw-usecases-zh adapter"
)


_logger = logging.getLogger("oktimas.awesome_openclaw_usecases_zh")


def is_awesome_openclaw_usecases_zh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_OPENCLAW_USECASES_ZH_AVAILABLE


def awesome_openclaw_usecases_zh_memory_add(text: str, namespace: str = "awesome_openclaw_usecases_zh") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-openclaw-usecases-zh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_openclaw_usecases_zh_memory_search(query: str, namespace: str = "awesome_openclaw_usecases_zh", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-openclaw-usecases-zh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_openclaw_usecases_zh_get_info() -> dict:
    """Return awesome-openclaw-usecases-zh integration info for discovery/registry."""
    return {
        "name": "awesome-openclaw-usecases-zh",
        "repo": "https://github.com/AlexAnys/awesome-openclaw-usecases-zh",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_OPENCLAW_USECASES_ZH_AVAILABLE,
        "load_error": _AWESOME_OPENCLAW_USECASES_ZH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_openclaw_usecases_zh_available",
            "awesome_openclaw_usecases_zh_memory_add",
            "awesome_openclaw_usecases_zh_memory_search",
        ],
    }


__all__ = [
    "is_awesome_openclaw_usecases_zh_available",
    "awesome_openclaw_usecases_zh_memory_add",
    "awesome_openclaw_usecases_zh_memory_search",
    "awesome_openclaw_usecases_zh_get_info",
]

if _AWESOME_OPENCLAW_USECASES_ZH_AVAILABLE:
    _logger.info("awesome-openclaw-usecases-zh adapter configured")
else:
    _logger.debug("awesome-openclaw-usecases-zh adapter not configured")
