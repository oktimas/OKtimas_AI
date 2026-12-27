"""openvswitch/ovs integration for OKTIMAS.

openvswitch/ovs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openvswitch/ovs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENVSWITCH_OVS_URL',)
_OPENVSWITCH_OVS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENVSWITCH_OVS_ENDPOINT = _val
        break
_OPENVSWITCH_OVS_AVAILABLE = bool(_OPENVSWITCH_OVS_ENDPOINT)
_OPENVSWITCH_OVS_IMPORT_ERROR = None if _OPENVSWITCH_OVS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openvswitch/ovs adapter"
)


_logger = logging.getLogger("oktimas.openvswitch_ovs")


def is_openvswitch_ovs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENVSWITCH_OVS_AVAILABLE


def openvswitch_ovs_memory_add(text: str, namespace: str = "openvswitch_ovs") -> str:
    """Store a note in the OKTIMAS memory layer under the openvswitch/ovs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openvswitch_ovs_memory_search(query: str, namespace: str = "openvswitch_ovs", k: int = 3) -> list:
    """Search OKTIMAS memory for openvswitch/ovs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openvswitch_ovs_get_info() -> dict:
    """Return openvswitch/ovs integration info for discovery/registry."""
    return {
        "name": "openvswitch/ovs",
        "repo": "https://github.com/openvswitch/ovs",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENVSWITCH_OVS_AVAILABLE,
        "load_error": _OPENVSWITCH_OVS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openvswitch_ovs_available",
            "openvswitch_ovs_memory_add",
            "openvswitch_ovs_memory_search",
        ],
    }


__all__ = [
    "is_openvswitch_ovs_available",
    "openvswitch_ovs_memory_add",
    "openvswitch_ovs_memory_search",
    "openvswitch_ovs_get_info",
]

if _OPENVSWITCH_OVS_AVAILABLE:
    _logger.info("openvswitch/ovs adapter configured")
else:
    _logger.debug("openvswitch/ovs adapter not configured")
