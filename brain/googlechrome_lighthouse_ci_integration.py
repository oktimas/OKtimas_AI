"""GoogleChrome/lighthouse-ci integration for OKTIMAS.

GoogleChrome/lighthouse-ci (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/googlechrome/lighthouse-ci

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOGLECHROME_LIGHTHOUSE_CI_URL',)
_GOOGLECHROME_LIGHTHOUSE_CI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOGLECHROME_LIGHTHOUSE_CI_ENDPOINT = _val
        break
_GOOGLECHROME_LIGHTHOUSE_CI_AVAILABLE = bool(_GOOGLECHROME_LIGHTHOUSE_CI_ENDPOINT)
_GOOGLECHROME_LIGHTHOUSE_CI_IMPORT_ERROR = None if _GOOGLECHROME_LIGHTHOUSE_CI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GoogleChrome/lighthouse-ci adapter"
)


_logger = logging.getLogger("oktimas.googlechrome_lighthouse_ci")


def is_googlechrome_lighthouse_ci_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOGLECHROME_LIGHTHOUSE_CI_AVAILABLE


def googlechrome_lighthouse_ci_memory_add(text: str, namespace: str = "googlechrome_lighthouse_ci") -> str:
    """Store a note in the OKTIMAS memory layer under the GoogleChrome/lighthouse-ci namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def googlechrome_lighthouse_ci_memory_search(query: str, namespace: str = "googlechrome_lighthouse_ci", k: int = 3) -> list:
    """Search OKTIMAS memory for GoogleChrome/lighthouse-ci notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def googlechrome_lighthouse_ci_get_info() -> dict:
    """Return GoogleChrome/lighthouse-ci integration info for discovery/registry."""
    return {
        "name": "GoogleChrome/lighthouse-ci",
        "repo": "https://github.com/googlechrome/lighthouse-ci",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOOGLECHROME_LIGHTHOUSE_CI_AVAILABLE,
        "load_error": _GOOGLECHROME_LIGHTHOUSE_CI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_googlechrome_lighthouse_ci_available",
            "googlechrome_lighthouse_ci_memory_add",
            "googlechrome_lighthouse_ci_memory_search",
        ],
    }


__all__ = [
    "is_googlechrome_lighthouse_ci_available",
    "googlechrome_lighthouse_ci_memory_add",
    "googlechrome_lighthouse_ci_memory_search",
    "googlechrome_lighthouse_ci_get_info",
]

if _GOOGLECHROME_LIGHTHOUSE_CI_AVAILABLE:
    _logger.info("GoogleChrome/lighthouse-ci adapter configured")
else:
    _logger.debug("GoogleChrome/lighthouse-ci adapter not configured")
