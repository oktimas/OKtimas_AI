"""InvoiceNinja integration for OKTIMAS.

Provides select InvoiceNinja capabilities integrated into the OKTIMAS framework.
InvoiceNinja is an open-source invoicing and billing platform.

License: AAL (Attribution Assurance License) - compatible with OKTIMAS
"""

from __future__ import annotations

import logging
import os
import requests

# InvoiceNinja integration - only load if available
_INVOICENINJA_AVAILABLE = False

try:
    # Check if we can import requests (needed for API calls)
    import requests
    _INVOICENINJA_AVAILABLE = True
except Exception:
    _INVOICENINJA_AVAILABLE = False

_logger = logging.getLogger("oktimas.invoiceninja")


def is_invoiceninja_available() -> bool:
    """Check if InvoiceNinja is available (via API)."""
    return _INVOICENINJA_AVAILABLE


def invoiceninja_get_info() -> dict:
    """Return InvoiceNinja integration info."""
    return {
        "name": "InvoiceNinja",
        "url": "https://github.com/invoiceninja/invoiceninja",
        "available": _INVOICENINJA_AVAILABLE,
        "note": "Requires InvoiceNinja instance URL and API token",
    }


def _get_client():
    """Get API client configuration from environment."""
    url = os.getenv("INVOICENINJA_URL")
    token = os.getenv("INVOICENINJA_TOKEN")
    if not url or not token:
        return None, None, "INVOICENINJA_URL and INVOICENINJA_TOKEN env vars required"
    return url.rstrip("/"), token, None


def invoiceninja_list_clients() -> dict:
    """List clients from InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available (requests not installed)"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/clients",
            headers={"X-API-TOKEN": token},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_create_client(data: dict) -> dict:
    """Create a client in InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/clients",
            headers={"X-API-TOKEN": token, "Content-Type": "application/json"},
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_create_invoice(data: dict) -> dict:
    """Create an invoice in InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/invoices",
            headers={"X-API-TOKEN": token, "Content-Type": "application/json"},
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_get_invoice(invoice_id: str) -> dict:
    """Get an invoice from InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/invoices/{invoice_id}",
            headers={"X-API-TOKEN": token},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_list_invoices(filters: dict = None) -> dict:
    """List invoices from InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        params = filters or {}
        resp = requests.get(
            f"{url}/api/v1/invoices",
            headers={"X-API-TOKEN": token},
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_list_products() -> dict:
    """List products from InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/products",
            headers={"X-API-TOKEN": token},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_create_product(data: dict) -> dict:
    """Create a product in InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/products",
            headers={"X-API-TOKEN": token, "Content-Type": "application/json"},
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_list_payments(filters: dict = None) -> dict:
    """List payments from InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        params = filters or {}
        resp = requests.get(
            f"{url}/api/v1/payments",
            headers={"X-API-TOKEN": token},
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_create_payment(data: dict) -> dict:
    """Create a payment in InvoiceNinja."""
    if not _INVOICENINJA_AVAILABLE:
        return {"error": "InvoiceNinja not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/payments",
            headers={"X-API-TOKEN": token, "Content-Type": "application/json"},
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def invoiceninja_memory_add(text: str, namespace: str = "invoiceninja") -> str:
    """Add memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def invoiceninja_memory_search(
    query: str, namespace: str = "invoiceninja", k: int = 3
) -> list:
    """Search memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


__all__ = [
    "is_invoiceninja_available",
    "invoiceninja_get_info",
    "invoiceninja_list_clients",
    "invoiceninja_create_client",
    "invoiceninja_list_invoices",
    "invoiceninja_create_invoice",
    "invoiceninja_get_invoice",
    "invoiceninja_list_products",
    "invoiceninja_create_product",
    "invoiceninja_list_payments",
    "invoiceninja_create_payment",
    "invoiceninja_memory_add",
    "invoiceninja_memory_search",
]

if _INVOICENINJA_AVAILABLE:
    _logger.info("InvoiceNinja integration loaded successfully")
else:
    _logger.debug("InvoiceNinja not available - integration will be no-op")