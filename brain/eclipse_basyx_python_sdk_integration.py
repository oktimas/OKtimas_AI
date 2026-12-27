"""Eclipse BaSyx Python SDK integration for OKTIMAS.

Eclipse BaSyx Python SDK (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclipse-basyx/basyx-python-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ECLIPSE_BASYX_PYTHON_SDK_URL',)
_ECLIPSE_BASYX_PYTHON_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ECLIPSE_BASYX_PYTHON_SDK_ENDPOINT = _val
        break
_ECLIPSE_BASYX_PYTHON_SDK_AVAILABLE = bool(_ECLIPSE_BASYX_PYTHON_SDK_ENDPOINT)
_ECLIPSE_BASYX_PYTHON_SDK_IMPORT_ERROR = None if _ECLIPSE_BASYX_PYTHON_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Eclipse BaSyx Python SDK adapter"
)


_logger = logging.getLogger("oktimas.eclipse_basyx_python_sdk")


def is_eclipse_basyx_python_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ECLIPSE_BASYX_PYTHON_SDK_AVAILABLE


def eclipse_basyx_python_sdk_memory_add(text: str, namespace: str = "eclipse_basyx_python_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the Eclipse BaSyx Python SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eclipse_basyx_python_sdk_memory_search(query: str, namespace: str = "eclipse_basyx_python_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for Eclipse BaSyx Python SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eclipse_basyx_python_sdk_get_info() -> dict:
    """Return Eclipse BaSyx Python SDK integration info for discovery/registry."""
    return {
        "name": "Eclipse BaSyx Python SDK",
        "repo": "https://github.com/eclipse-basyx/basyx-python-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _ECLIPSE_BASYX_PYTHON_SDK_AVAILABLE,
        "load_error": _ECLIPSE_BASYX_PYTHON_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eclipse_basyx_python_sdk_available",
            "eclipse_basyx_python_sdk_memory_add",
            "eclipse_basyx_python_sdk_memory_search",
        ],
    }


__all__ = [
    "is_eclipse_basyx_python_sdk_available",
    "eclipse_basyx_python_sdk_memory_add",
    "eclipse_basyx_python_sdk_memory_search",
    "eclipse_basyx_python_sdk_get_info",
]

if _ECLIPSE_BASYX_PYTHON_SDK_AVAILABLE:
    _logger.info("Eclipse BaSyx Python SDK adapter configured")
else:
    _logger.debug("Eclipse BaSyx Python SDK adapter not configured")
