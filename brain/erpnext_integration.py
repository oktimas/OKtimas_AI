"""ERPNext integration for OKTIMAS.

Provides select ERPNext capabilities integrated into the OKTIMAS framework.
ERPNext is a full-featured open-source ERP system.

License: Frappe License (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# ERPNext integration - only load if available
_ERPNEXT_AVAILABLE = False

try:
    import frappe
    _ERPNEXT_AVAILABLE = True
except Exception:
    _ERPNEXT_AVAILABLE = False

_logger = logging.getLogger("oktimas.erpnext")


def is_erpnext_available() -> bool:
    """Check if ERPNext is available."""
    return _ERPNEXT_AVAILABLE


def erpnext_get_info() -> dict:
    """Return ERPNext integration info."""
    return {
        "name": "ERPNext",
        "url": "https://github.com/frappe/erpnext",
        "available": _ERPNEXT_AVAILABLE,
    }


def erpnext_create_doc(doctype: str, data: dict) -> dict:
    """Create a document in ERPNext."""
    if not _ERPNEXT_AVAILABLE:
        return {"error": "ERPNext not available"}
    try:
        doc = frappe.get_doc({"doctype": doctype, **data})
        doc.insert()
        return {"name": doc.name, "doctype": doctype}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def erpnext_get_doc(doctype: str, name: str) -> dict:
    """Get a document from ERPNext."""
    if not _ERPNEXT_AVAILABLE:
        return {"error": "ERPNext not available"}
    try:
        doc = frappe.get_doc(doctype, name)
        return doc.as_dict()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def erpnext_search(doctype: str, filters: dict = None, fields: list = None) -> list:
    """Search documents in ERPNext."""
    if not _ERPNEXT_AVAILABLE:
        return []
    try:
        return frappe.get_all(doctype, filters=filters or {}, fields=fields or ["*"])
    except Exception as e:  # noqa: BLE001
        return [{"error": str(e)[:200]}]


def erpnext_list_doctypes() -> list:
    """List all DocTypes in ERPNext."""
    if not _ERPNEXT_AVAILABLE:
        return []
    try:
        return frappe.get_all("DocType", fields=["name", "module"])
    except Exception as e:  # noqa: BLE001
        return [{"error": str(e)[:200]}]


def erpnext_memory_add(text: str, namespace: str = "erpnext") -> str:
    """Add memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def erpnext_memory_search(
    query: str, namespace: str = "erpnext", k: int = 3
) -> list:
    """Search memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


__all__ = [
    "is_erpnext_available",
    "erpnext_get_info",
    "erpnext_list_doctypes",
    "erpnext_create_doc",
    "erpnext_get_doc",
    "erpnext_search",
    "erpnext_memory_add",
    "erpnext_memory_search",
]

if _ERPNEXT_AVAILABLE:
    _logger.info("ERPNext integration loaded successfully")
else:
    _logger.debug("ERPNext not available - integration will be no-op")