"""tencent-ailab/IP-Adapter integration for OKTIMAS.

tencent-ailab/IP-Adapter (Apache-2.0) [1652] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tencent-ailab/IP-Adapter

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IP_ADAPTER_URL',)
_IP_ADAPTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IP_ADAPTER_ENDPOINT = _val
        break
_IP_ADAPTER_AVAILABLE = bool(_IP_ADAPTER_ENDPOINT)
_IP_ADAPTER_IMPORT_ERROR = None if _IP_ADAPTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tencent-ailab/IP-Adapter adapter"
)


_logger = logging.getLogger("oktimas.ip_adapter")


def is_ip_adapter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IP_ADAPTER_AVAILABLE


def ip_adapter_memory_add(text: str, namespace: str = "ip_adapter") -> str:
    """Store a note in the OKTIMAS memory layer under the tencent-ailab/IP-Adapter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ip_adapter_memory_search(query: str, namespace: str = "ip_adapter", k: int = 3) -> list:
    """Search OKTIMAS memory for tencent-ailab/IP-Adapter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ip_adapter_get_info() -> dict:
    """Return tencent-ailab/IP-Adapter integration info for discovery/registry."""
    return {
        "name": "tencent-ailab/IP-Adapter",
        "repo": "https://github.com/tencent-ailab/IP-Adapter",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _IP_ADAPTER_AVAILABLE,
        "load_error": _IP_ADAPTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ip_adapter_available",
            "ip_adapter_memory_add",
            "ip_adapter_memory_search",
        ],
    }


__all__ = [
    "is_ip_adapter_available",
    "ip_adapter_memory_add",
    "ip_adapter_memory_search",
    "ip_adapter_get_info",
]

if _IP_ADAPTER_AVAILABLE:
    _logger.info("tencent-ailab/IP-Adapter adapter configured")
else:
    _logger.debug("tencent-ailab/IP-Adapter adapter not configured")
