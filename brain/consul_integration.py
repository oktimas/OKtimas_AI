"""Consul integration for OKTIMAS.

Consul (unverified) [383] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashicorp/consul

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CONSUL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONSUL_ENDPOINT = _val
        break
_CONSUL_AVAILABLE = bool(_CONSUL_ENDPOINT)
_CONSUL_IMPORT_ERROR = None if _CONSUL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Consul adapter"
)


_logger = logging.getLogger("oktimas.consul")


def is_consul_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONSUL_AVAILABLE


def consul_memory_add(text: str, namespace: str = "consul") -> str:
    """Store a note in the OKTIMAS memory layer under the Consul namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def consul_memory_search(query: str, namespace: str = "consul", k: int = 3) -> list:
    """Search OKTIMAS memory for Consul notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def consul_get_info() -> dict:
    """Return Consul integration info for discovery/registry."""
    return {
        "name": "Consul",
        "repo": "https://github.com/hashicorp/consul",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONSUL_AVAILABLE,
        "load_error": _CONSUL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_consul_available",
            "consul_memory_add",
            "consul_memory_search",
        ],
    }


__all__ = [
    "is_consul_available",
    "consul_memory_add",
    "consul_memory_search",
    "consul_get_info",
]

if _CONSUL_AVAILABLE:
    _logger.info("Consul adapter configured")
else:
    _logger.debug("Consul adapter not configured")
