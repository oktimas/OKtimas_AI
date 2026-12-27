"""PrestaShop integration for OKTIMAS — native Web Service client (clean-room).

Facts (PrestaShop Web Service, official docs):
* Base     : ``{store_url}/api/``
* Auth     : HTTP Basic — username = API key, password = "" (empty)
             (or ``ws_key`` query parameter)
* Output   : ``?output_format=JSON`` returns JSON (else XML)
* Resources: /api/products, /api/products/{id}, /api/orders, /api/orders/{id},
             /api/customers, /api/customers/{id}, /api/categories
* Writes   : POST/PUT with XML body (Web Service schema) — gated below.

PyPI ``prestashop`` (GPL-3) aur ``prestashop-webservice`` (MIT, third-party)
available hain, lekin ye module clean-room native client hai (no code copied;
GPL risk avoided).

Safety
------
* Import never blocked; missing httpx => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``PRESTASHOP_ENV=sandbox``). Production double-gated:
  ``PRESTASHOP_ENV=production`` + ``PRESTASHOP_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PUT/DELETE) require ``PRESTASHOP_ALLOW_WRITE=1``.
* API key only from env ``PRESTASHOP_API_KEY``; never logged.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.prestashop")

_ENV_KEYS = ("PRESTASHOP_BASE_URL", "PRESTASHOP_API_KEY", "PRESTASHOP_ENV",
             "PRESTASHOP_ALLOW_LIVE", "PRESTASHOP_ALLOW_WRITE")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_prestashop_available() -> bool:
    return _httpx() is not None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("PRESTASHOP_ENV") or "sandbox").strip().lower()
    base = (os.getenv("PRESTASHOP_BASE_URL") or "").strip().rstrip("/")
    key = (os.getenv("PRESTASHOP_API_KEY") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "PRESTASHOP_ENV must be 'sandbox' or 'production', got %r" % env}
    if not base or not key:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set PRESTASHOP_BASE_URL and "
                          "PRESTASHOP_API_KEY")}
    if env == "production" and os.getenv("PRESTASHOP_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production PrestaShop refused: set PRESTASHOP_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("PRESTASHOP_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set PRESTASHOP_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "base": base, "api_key": key}


def prestashop_config_summary() -> dict[str, Any]:
    env = (os.getenv("PRESTASHOP_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "base_url_present": bool(os.getenv("PRESTASHOP_BASE_URL")),
        "ready": bool(state.get("ok")),
        "api_key_present": bool(os.getenv("PRESTASHOP_API_KEY")),
        "live_gate": "PRESTASHOP_ALLOW_LIVE=1",
        "write_gate": "PRESTASHOP_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _request(method: str, path: str, *, params: Mapping[str, Any] | None = None,
             body: str | None = None, content_type: str = "application/xml",
             require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    state = _env_state(require_write=require_write or method in ("POST", "PUT", "DELETE"))
    if not state.get("ok"):
        return dict(state)
    path = str(path or "").strip()
    if not path.startswith("/"):
        path = "/" + path
    query = {"output_format": "JSON"}
    query.update(dict(params or {}))
    url = state["base"] + "/api" + path + "?" + urlencode(query)
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = content_type
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url, auth=(state["api_key"], ""),
                                      headers=headers,
                                      content=body.encode("utf-8") if body else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": state["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# reads
# --------------------------------------------------------------------------- #
def prestashop_list_products(limit: int = 20, display: str = "full") -> dict[str, Any]:
    return _request("GET", "/products", params={"limit": f"{int(limit or 20)},1",
                                                 "display": display})


def prestashop_get_product(product_id: str) -> dict[str, Any]:
    product_id = str(product_id or "").strip()
    if not product_id:
        return {"ok": False, "error": "product_id is required"}
    return _request("GET", f"/products/{product_id}")


def prestashop_list_orders(limit: int = 20, display: str = "full") -> dict[str, Any]:
    return _request("GET", "/orders", params={"limit": f"{int(limit or 20)},1",
                                               "display": display})


def prestashop_get_order(order_id: str) -> dict[str, Any]:
    order_id = str(order_id or "").strip()
    if not order_id:
        return {"ok": False, "error": "order_id is required"}
    return _request("GET", f"/orders/{order_id}")


def prestashop_list_customers(limit: int = 20, display: str = "full") -> dict[str, Any]:
    return _request("GET", "/customers", params={"limit": f"{int(limit or 20)},1",
                                                  "display": display})


def prestashop_get_customer(customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return _request("GET", f"/customers/{customer_id}")


def prestashop_list_categories(limit: int = 50, display: str = "full") -> dict[str, Any]:
    return _request("GET", "/categories", params={"limit": f"{int(limit or 50)},1",
                                                   "display": display})


# --------------------------------------------------------------------------- #
# writes (gated; Web Service XML schema)
# --------------------------------------------------------------------------- #
def prestashop_create_resource(resource: str, xml_body: str) -> dict[str, Any]:
    resource = str(resource or "").strip().strip("/")
    if not resource:
        return {"ok": False, "error": "resource is required"}
    if not isinstance(xml_body, str) or not xml_body.strip():
        return {"ok": False, "error": "xml_body is required (PrestaShop WS schema XML)"}
    return _request("POST", f"/{resource}", body=xml_body, require_write=True)


def prestashop_update_resource(resource: str, resource_id: str, xml_body: str) -> dict[str, Any]:
    resource = str(resource or "").strip().strip("/")
    resource_id = str(resource_id or "").strip()
    if not resource or not resource_id:
        return {"ok": False, "error": "resource and resource_id are required"}
    if not isinstance(xml_body, str) or not xml_body.strip():
        return {"ok": False, "error": "xml_body is required (PrestaShop WS schema XML)"}
    return _request("PUT", f"/{resource}/{resource_id}", body=xml_body, require_write=True)


def prestashop_delete_resource(resource: str, resource_id: str) -> dict[str, Any]:
    resource = str(resource or "").strip().strip("/")
    resource_id = str(resource_id or "").strip()
    if not resource or not resource_id:
        return {"ok": False, "error": "resource and resource_id are required"}
    return _request("DELETE", f"/{resource}/{resource_id}", require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def prestashop_get_info() -> dict[str, Any]:
    return {
        "name": "PrestaShop Web Service",
        "license": "native clean-room client (PrestaShop WS docs; no code copied)",
        "available": is_prestashop_available(),
        "env_required": ["PRESTASHOP_BASE_URL", "PRESTASHOP_API_KEY"],
        "env_present": {
            "PRESTASHOP_BASE_URL": bool(os.getenv("PRESTASHOP_BASE_URL")),
            "PRESTASHOP_API_KEY": bool(os.getenv("PRESTASHOP_API_KEY")),
        },
        "default_env": "sandbox",
        "live_gate": "PRESTASHOP_ENV=production + PRESTASHOP_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "PRESTASHOP_ALLOW_WRITE=1",
        "capabilities": [
            "is_prestashop_available",
            "prestashop_config_summary",
            "prestashop_list_products",
            "prestashop_get_product",
            "prestashop_list_orders",
            "prestashop_get_order",
            "prestashop_list_customers",
            "prestashop_get_customer",
            "prestashop_list_categories",
            "prestashop_create_resource",
            "prestashop_update_resource",
            "prestashop_delete_resource",
        ],
    }


__all__ = [
    "is_prestashop_available",
    "prestashop_get_info",
    "prestashop_config_summary",
    "prestashop_list_products",
    "prestashop_get_product",
    "prestashop_list_orders",
    "prestashop_get_order",
    "prestashop_list_customers",
    "prestashop_get_customer",
    "prestashop_list_categories",
    "prestashop_create_resource",
    "prestashop_update_resource",
    "prestashop_delete_resource",
]
