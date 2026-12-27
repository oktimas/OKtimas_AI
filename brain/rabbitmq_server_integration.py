"""RabbitMQ integration for OKTIMAS.

RabbitMQ (unverified) [1143] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rabbitmq/rabbitmq-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RABBITMQ_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RABBITMQ_SERVER_ENDPOINT = _val
        break
_RABBITMQ_SERVER_AVAILABLE = bool(_RABBITMQ_SERVER_ENDPOINT)
_RABBITMQ_SERVER_IMPORT_ERROR = None if _RABBITMQ_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RabbitMQ adapter"
)


_logger = logging.getLogger("oktimas.rabbitmq_server")


def is_rabbitmq_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RABBITMQ_SERVER_AVAILABLE


def rabbitmq_server_memory_add(text: str, namespace: str = "rabbitmq_server") -> str:
    """Store a note in the OKTIMAS memory layer under the RabbitMQ namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rabbitmq_server_memory_search(query: str, namespace: str = "rabbitmq_server", k: int = 3) -> list:
    """Search OKTIMAS memory for RabbitMQ notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rabbitmq_server_get_info() -> dict:
    """Return RabbitMQ integration info for discovery/registry."""
    return {
        "name": "RabbitMQ",
        "repo": "https://github.com/rabbitmq/rabbitmq-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _RABBITMQ_SERVER_AVAILABLE,
        "load_error": _RABBITMQ_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rabbitmq_server_available",
            "rabbitmq_server_memory_add",
            "rabbitmq_server_memory_search",
        ],
    }


__all__ = [
    "is_rabbitmq_server_available",
    "rabbitmq_server_memory_add",
    "rabbitmq_server_memory_search",
    "rabbitmq_server_get_info",
]

if _RABBITMQ_SERVER_AVAILABLE:
    _logger.info("RabbitMQ adapter configured")
else:
    _logger.debug("RabbitMQ adapter not configured")
