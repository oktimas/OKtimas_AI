"""detect-secrets integration for OKTIMAS.

detect-secrets (Apache Software License) [1574] — optional Python package bridge with OKTIMAS memory.
https://github.com/Yelp/detect-secrets

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DETECT_SECRETS_AVAILABLE = False
_DETECT_SECRETS_IMPORT_ERROR = None
try:
    import detect_secrets  # type: ignore
    _DETECT_SECRETS_AVAILABLE = True
    _DETECT_SECRETS_IMPORT_ERROR = None
except BaseException as exc:
    _DETECT_SECRETS_AVAILABLE = False
    _DETECT_SECRETS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.detect_secrets")
_ENV_REQUIRED = ()


def is_detect_secrets_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DETECT_SECRETS_AVAILABLE


def detect_secrets_memory_add(text: str, namespace: str = "detect_secrets") -> str:
    """Store a note in the OKTIMAS memory layer under the detect-secrets namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def detect_secrets_memory_search(query: str, namespace: str = "detect_secrets", k: int = 3) -> list:
    """Search OKTIMAS memory for detect-secrets notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def detect_secrets_get_info() -> dict:
    """Return detect-secrets integration info for discovery/registry."""
    info = {
        "name": "detect-secrets",
        "repo": "https://github.com/Yelp/detect-secrets",
        "license": "Apache Software License",
        "package": "detect-secrets",
        "available": _DETECT_SECRETS_AVAILABLE,
        "load_error": _DETECT_SECRETS_IMPORT_ERROR,
        "capabilities": [
            "is_detect_secrets_available",
            "detect_secrets_memory_add",
            "detect_secrets_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_detect_secrets_available",
    "detect_secrets_memory_add",
    "detect_secrets_memory_search",
    "detect_secrets_get_info",
]

if _DETECT_SECRETS_AVAILABLE:
    _logger.info("detect-secrets integration loaded")
else:
    _logger.debug("detect-secrets not available - no-op bridge")
