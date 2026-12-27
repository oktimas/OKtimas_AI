"""Akaunting integration for OKTIMAS.

Provides select Akaunting capabilities integrated into the OKTIMAS framework.
Akaunting is an open-source accounting software.

License: GPL-3.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
import os
import requests

# Akaunting integration - only load if available
_AKAUNTING_AVAILABLE = False

try:
    import requests
    _AKAUNTING_AVAILABLE = True
except Exception:
    _AKAUNTING_AVAILABLE = False

_logger = logging.getLogger("oktimas.akaunting")


def is_akaunting_available() -> bool:
    """Check if Akaunting is available (via API)."""
    return _AKAUNTING_AVAILABLE


def akaunting_get_info() -> dict:
    """Return Akaunting integration info."""
    return {
        "name": "Akaunting",
        "url": "https://github.com/akaunting/akaunting",
        "available": _AKAUNTING_AVAILABLE,
        "note": "Requires Akaunting instance URL and API token",
    }


def _get_client():
    """Get API client configuration from environment."""
    url = os.getenv("AKAUNTING_URL")
    token = os.getenv("AKAUNTING_TOKEN")
    if not url or not token:
        return None, None, "AKAUNTING_URL and AKAUNTING_TOKEN env vars required"
    return url.rstrip("/"), token, None


def akaunting_list_invoices() -> dict:
    """List invoices from Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available (requests not installed)"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/invoices",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_create_invoice(data: dict) -> dict:
    """Create an invoice in Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/invoices",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_list_contacts() -> dict:
    """List contacts from Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/contacts",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_create_contact(data: dict) -> dict:
    """Create a contact (customer/vendor) in Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/contacts",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_list_products() -> dict:
    """List items/products from Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/items",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_memory_add(text: str, namespace: str = "akaunting") -> str:
    """Add memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def akaunting_memory_search(
    query: str, namespace: str = "akaunting", k: int = 3
) -> list:
    """Search memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


def akaunting_list_companies() -> dict:
    """List companies from Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/companies",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_create_company(data: dict) -> dict:
    """Create a companie in Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/companies",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_list_customers() -> dict:
    """List customers from Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/customers",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_create_customer(data: dict) -> dict:
    """Create a customer in Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/customers",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_list_vendors() -> dict:
    """List vendors from Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/vendors",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_create_vendor(data: dict) -> dict:
    """Create a vendor in Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/vendors",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_list_bills() -> dict:
    """List bills from Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/bills",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def akaunting_create_bill(data: dict) -> dict:
    """Create a bill in Akaunting."""
    if not _AKAUNTING_AVAILABLE:
        return {"error": "Akaunting not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/bills",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


__all__ = [
    "akaunting_create_bill",
    "akaunting_list_bills",
    "akaunting_create_vendor",
    "akaunting_list_vendors",
    "akaunting_create_customer",
    "akaunting_list_customers",
    "akaunting_create_company",
    "akaunting_list_companies",
    "is_akaunting_available",
    "akaunting_get_info",
    "akaunting_list_invoices",
    "akaunting_create_invoice",
    "akaunting_list_contacts",
    "akaunting_create_contact",
    "akaunting_list_products",
    "akaunting_memory_add",
    "akaunting_memory_search",
]

if _AKAUNTING_AVAILABLE:
    _logger.info("Akaunting integration loaded successfully")
else:
    _logger.debug("Akaunting not available - integration will be no-op")