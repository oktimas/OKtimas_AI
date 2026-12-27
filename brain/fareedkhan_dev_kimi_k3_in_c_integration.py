"""K3 integration for OKTIMAS.

K3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fareedkhan-dev/kimi-k3-in-c

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FAREEDKHAN_DEV_KIMI_K3_IN_C_URL',)
_FAREEDKHAN_DEV_KIMI_K3_IN_C_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FAREEDKHAN_DEV_KIMI_K3_IN_C_ENDPOINT = _val
        break
_FAREEDKHAN_DEV_KIMI_K3_IN_C_AVAILABLE = bool(_FAREEDKHAN_DEV_KIMI_K3_IN_C_ENDPOINT)
_FAREEDKHAN_DEV_KIMI_K3_IN_C_IMPORT_ERROR = None if _FAREEDKHAN_DEV_KIMI_K3_IN_C_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the K3 adapter"
)


_logger = logging.getLogger("oktimas.fareedkhan_dev_kimi_k3_in_c")


def is_fareedkhan_dev_kimi_k3_in_c_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FAREEDKHAN_DEV_KIMI_K3_IN_C_AVAILABLE


def fareedkhan_dev_kimi_k3_in_c_memory_add(text: str, namespace: str = "fareedkhan_dev_kimi_k3_in_c") -> str:
    """Store a note in the OKTIMAS memory layer under the K3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fareedkhan_dev_kimi_k3_in_c_memory_search(query: str, namespace: str = "fareedkhan_dev_kimi_k3_in_c", k: int = 3) -> list:
    """Search OKTIMAS memory for K3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fareedkhan_dev_kimi_k3_in_c_get_info() -> dict:
    """Return K3 integration info for discovery/registry."""
    return {
        "name": "K3",
        "repo": "https://github.com/fareedkhan-dev/kimi-k3-in-c",
        "license": "unverified",
        "kind": "adapter",
        "available": _FAREEDKHAN_DEV_KIMI_K3_IN_C_AVAILABLE,
        "load_error": _FAREEDKHAN_DEV_KIMI_K3_IN_C_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fareedkhan_dev_kimi_k3_in_c_available",
            "fareedkhan_dev_kimi_k3_in_c_memory_add",
            "fareedkhan_dev_kimi_k3_in_c_memory_search",
        ],
    }


__all__ = [
    "is_fareedkhan_dev_kimi_k3_in_c_available",
    "fareedkhan_dev_kimi_k3_in_c_memory_add",
    "fareedkhan_dev_kimi_k3_in_c_memory_search",
    "fareedkhan_dev_kimi_k3_in_c_get_info",
]

if _FAREEDKHAN_DEV_KIMI_K3_IN_C_AVAILABLE:
    _logger.info("K3 adapter configured")
else:
    _logger.debug("K3 adapter not configured")
