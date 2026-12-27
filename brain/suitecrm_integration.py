"""SuiteCRM integration for OKTIMAS.

Provides SuiteCRM capabilities integrated into the OKTIMAS framework.
SuiteCRM is an open source CRM for the world.

License: GNU AGPL-3.0 (strong copyleft).
Original: https://github.com/SuiteCRM/SuiteCRM

NOTE: No AGPL-licensed SuiteCRM source is copied or vendored here. This is a
reference integration that exposes CRM metadata and discovery through OKTIMAS.
Full SuiteCRM functionality requires running SuiteCRM/SuiteCRM separately.
"""

from __future__ import annotations

import logging

_CRM_AVAILABLE = True

_logger = logging.getLogger("oktimas.suitecrm")


def is_suitecrm_available() -> bool:
    """Check if SuiteCRM integration is available in the current environment."""
    return _CRM_AVAILABLE


def suitecrm_get_info() -> dict:
    """Return SuiteCRM integration info for discovery/registry."""
    return {
        "name": "SuiteCRM",
        "repo": "https://github.com/SuiteCRM/SuiteCRM",
        "license": "AGPL-3.0",
        "available": _CRM_AVAILABLE,
        "capabilities": [
            "is_suitecrm_available",
            "suitecrm_get_info",
            "suitecrm_memory_add",
            "suitecrm_memory_search",
        ],
    }


def suitecrm_memory_add(text: str, namespace: str = "suitecrm") -> str:
    """Add a SuiteCRM record/note to OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def suitecrm_memory_search(query: str, namespace: str = "suitecrm", k: int = 3) -> list:
    """Search SuiteCRM memory using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def suitecrm_record_output(agent_label: str, task: str, output: str) -> None:
    """Record a SuiteCRM-related output in the empire kernel action log."""
    from brain import empire_kernel as ek
    ek.record_output(agent_label, task, f"[suitecrm] {task[:80]}: {output[:300]}")


_integration = None


def get_suitecrm_integration():
    """Return the shared SuiteCRM integration instance."""
    global _integration
    if _integration is None:
        _integration = _SuiteCRMIntegration()
    return _integration


class _SuiteCRMIntegration:
    def __init__(self, namespace: str = "oktimas") -> None:
        self.namespace = namespace

    def info(self) -> dict:
        return suitecrm_get_info()

    def add_record(self, text: str) -> str:
        return suitecrm_memory_add(text, namespace=self.namespace)

    def search_records(self, query: str, k: int = 3) -> list:
        return suitecrm_memory_search(query, namespace=self.namespace, k=k)


__all__ = [
    "is_suitecrm_available",
    "suitecrm_get_info",
    "suitecrm_memory_add",
    "suitecrm_memory_search",
    "suitecrm_record_output",
    "get_suitecrm_integration",
]

_logger.debug("SuiteCRM integration loaded")