"""Magento 2 integration for OKTIMAS — native REST client (clean-room).

Why native
----------
Row #372 ka ``magento/*`` org-specific Python SDK nahi deta. PyPI ka ``magento``
package (BSD-3, fulfilio) Magento 1-era Core API client hai, Magento 2 REST ke
liye suitable nahi. Magento 2 ka official interface REST API hai (Bearer admin
token), is liye ye clean-room native client hai (no code copied).

Verified Magento 2 REST surface (official docs):
* POST /rest/V1/integration/admin/token            body {username, password} -> token
* GET  /rest/V1/products?searchCriteria[pageSize]=N
* GET  /rest/V1/products/{sku}
* GET  /rest/V1/orders?searchCriteria[pageSize]=N
* GET  /rest/V1/orders/{orderId}
* GET  /rest/V1/customers/search?searchCriteria[pageSize]=N
* GET  /rest/V1/store/storeConfigs
* Auth on every call: ``Authorization: Bearer <admin token>``

Safety
------
* Import never blocked; missing httpx => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``MAGENTO_ENV=sandbox``). Production double-gated:
  ``MAGENTO_ENV=production`` + ``MAGENTO_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PUT/DELETE) require ``MAGENTO_ALLOW_WRITE=1``.
* Admin password/token only from env: ``MAGENTO_ADMIN_USERNAME``,
  ``MAGENTO_ADMIN_PASSWORD``, ``MAGENTO_ACCESS_TOKEN``; never logged.
"""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Any, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.magento")

_ENV_KEYS = ("MAGENTO_BASE_URL", "MAGENTO_ADMIN_USERNAME", "MAGENTO_ADMIN_PASSWORD",
             "MAGENTO_ACCESS_TOKEN", "MAGENTO_ENV", "MAGENTO_ALLOW_LIVE",
             "MAGENTO_ALLOW_WRITE")
_TOKEN_CACHE: dict[str, dict[str, Any]] = {}


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_magento_available() -> bool:
    return _httpx() is not None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("MAGENTO_ENV") or "sandbox").strip().lower()
    base = (os.getenv("MAGENTO_BASE_URL") or "").strip().rstrip("/")
    token = (os.getenv("MAGENTO_ACCESS_TOKEN") or "").strip()
    user = (os.getenv("MAGENTO_ADMIN_USERNAME") or "").strip()
    password = (os.getenv("MAGENTO_ADMIN_PASSWORD") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "MAGENTO_ENV must be 'sandbox' or 'production', got %r" % env}
    if not base:
        return {"ok": False, "env": env,
                "error": "missing credentials: set MAGENTO_BASE_URL"}
    if not token and not (user and password):
        return {"ok": False, "env": env,
                "error": ("missing credentials: set MAGENTO_ACCESS_TOKEN or "
                          "MAGENTO_ADMIN_USERNAME + MAGENTO_ADMIN_PASSWORD")}
    if env == "production" and os.getenv("MAGENTO_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Magento refused: set MAGENTO_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("MAGENTO_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set MAGENTO_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "base": base, "token": token,
            "user": user, "password": password}


def magento_config_summary() -> dict[str, Any]:
    env = (os.getenv("MAGENTO_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "base_url_present": bool(os.getenv("MAGENTO_BASE_URL")),
        "ready": bool(state.get("ok")),
        "access_token_present": bool(os.getenv("MAGENTO_ACCESS_TOKEN")),
        "admin_user_present": bool(os.getenv("MAGENTO_ADMIN_USERNAME")),
        "live_gate": "MAGENTO_ALLOW_LIVE=1",
        "write_gate": "MAGENTO_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def magento_clear_token_cache() -> dict[str, Any]:
    _TOKEN_CACHE.clear()
    return {"ok": True, "cleared": True}


def _fetch_token(base: str, user: str, password: str) -> dict[str, Any]:
    key = base + "|" + user
    cached = _TOKEN_CACHE.get(key)
    if cached and cached.get("expires_at", 0) > time.time() + 60:
        return {"ok": True, "token": cached["token"], "cached": True}
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.post(base + "/rest/V1/integration/admin/token",
                                   json={"username": user, "password": password})
        token = response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text.strip('"')
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    if not response.is_success:
        return {"ok": False, "status": response.status_code,
                "error": f"HTTP {response.status_code}"}
    if not isinstance(token, str) or not token:
        return {"ok": False, "error": "no token in Magento response"}
    _TOKEN_CACHE[key] = {"token": token, "expires_at": time.time() + 3600}
    return {"ok": True, "token": token, "cached": False}


def magento_auth_token() -> dict[str, Any]:
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    if state["token"]:
        return {"ok": True, "env": state["env"], "token": state["token"], "cached": True}
    got = _fetch_token(state["base"], state["user"], state["password"])
    if got.get("ok"):
        got["env"] = state["env"]
    return got


def _request(method: str, path: str, *, params: Mapping[str, Any] | None = None,
             json_body: Any = None, require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    state = _env_state(require_write=require_write or method in ("POST", "PUT", "DELETE"))
    if not state.get("ok"):
        return dict(state)
    token = state["token"]
    if not token:
        got = _fetch_token(state["base"], state["user"], state["password"])
        if not got.get("ok"):
            return got
        token = got["token"]
    path = str(path or "").strip()
    if not path.startswith("/"):
        path = "/" + path
    url = state["base"] + path
    if params:
        url += ("&" if "?" in url else "?") + urlencode(params)
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if json_body is not None:
        headers["Content-Type"] = "application/json"
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url, headers=headers,
                                      content=json.dumps(json_body) if json_body is not None else None)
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
def magento_list_products(page_size: int = 20, current_page: int = 1) -> dict[str, Any]:
    return _request("GET", "/rest/V1/products",
                    params={"searchCriteria[pageSize]": int(page_size or 20),
                            "searchCriteria[currentPage]": int(current_page or 1)})


def magento_get_product(sku: str) -> dict[str, Any]:
    sku = str(sku or "").strip()
    if not sku:
        return {"ok": False, "error": "sku is required"}
    return _request("GET", f"/rest/V1/products/{sku}")


def magento_list_orders(page_size: int = 20, current_page: int = 1) -> dict[str, Any]:
    return _request("GET", "/rest/V1/orders",
                    params={"searchCriteria[pageSize]": int(page_size or 20),
                            "searchCriteria[currentPage]": int(current_page or 1)})


def magento_get_order(order_id: str) -> dict[str, Any]:
    order_id = str(order_id or "").strip()
    if not order_id:
        return {"ok": False, "error": "order_id is required"}
    return _request("GET", f"/rest/V1/orders/{order_id}")


def magento_list_customers(page_size: int = 20, current_page: int = 1) -> dict[str, Any]:
    return _request("GET", "/rest/V1/customers/search",
                    params={"searchCriteria[pageSize]": int(page_size or 20),
                            "searchCriteria[currentPage]": int(current_page or 1)})


def magento_get_customer(customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return _request("GET", f"/rest/V1/customers/{customer_id}")


def magento_get_store_configs() -> dict[str, Any]:
    return _request("GET", "/rest/V1/store/storeConfigs")


# --------------------------------------------------------------------------- #
# writes (gated)
# --------------------------------------------------------------------------- #
def magento_update_product(sku: str, payload: Mapping[str, Any]) -> dict[str, Any]:
    sku = str(sku or "").strip()
    if not sku:
        return {"ok": False, "error": "sku is required"}
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    body = dict(payload)
    body.setdefault("sku", sku)
    return _request("PUT", f"/rest/V1/products/{sku}", json_body=body, require_write=True)


def magento_create_product(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    return _request("POST", "/rest/V1/products", json_body=dict(payload), require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def magento_get_info() -> dict[str, Any]:
    return {
        "name": "Magento 2 (Adobe Commerce)",
        "license": "native clean-room client (Magento REST API docs; no code copied)",
        "available": is_magento_available(),
        "env_required": ["MAGENTO_BASE_URL", "MAGENTO_ACCESS_TOKEN or admin credentials"],
        "env_present": {
            "MAGENTO_BASE_URL": bool(os.getenv("MAGENTO_BASE_URL")),
            "MAGENTO_ACCESS_TOKEN": bool(os.getenv("MAGENTO_ACCESS_TOKEN")),
            "MAGENTO_ADMIN_USERNAME": bool(os.getenv("MAGENTO_ADMIN_USERNAME")),
        },
        "default_env": "sandbox",
        "live_gate": "MAGENTO_ENV=production + MAGENTO_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "MAGENTO_ALLOW_WRITE=1",
        "capabilities": [
            "is_magento_available",
            "magento_config_summary",
            "magento_auth_token",
            "magento_clear_token_cache",
            "magento_list_products",
            "magento_get_product",
            "magento_list_orders",
            "magento_get_order",
            "magento_list_customers",
            "magento_get_customer",
            "magento_get_store_configs",
            "magento_update_product",
            "magento_create_product",
        ],
    }


__all__ = [
    "is_magento_available",
    "magento_get_info",
    "magento_config_summary",
    "magento_auth_token",
    "magento_clear_token_cache",
    "magento_list_products",
    "magento_get_product",
    "magento_list_orders",
    "magento_get_order",
    "magento_list_customers",
    "magento_get_customer",
    "magento_get_store_configs",
    "magento_update_product",
    "magento_create_product",
]
