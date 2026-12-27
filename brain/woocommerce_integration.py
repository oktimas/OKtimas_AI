"""WooCommerce integration for OKTIMAS — official ``woocommerce`` Python API wrapper.

Official artefact
-----------------
* Repo   : https://github.com/woocommerce/wc-api-python (MIT, verified 2026-12-19)
* Package: ``woocommerce==3.0.0`` (PyPI)
* API    : WooCommerce REST API v3 (``/wp-json/wc/v3``) via ``woocommerce.API``.

Verified SDK usage (offline):
    from woocommerce import API
    api = API(url="https://store.example", consumer_key="ck_...",
              consumer_secret="cs_...", version="wc/v3", timeout=30)
    api.get("products", params={"per_page": 10})
    api.post("products", data={...})

Auth: consumer key/secret pair; module lets the SDK choose its own auth
(query-string or Basic) — keys never logged.

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``WOOCOMMERCE_ENV=sandbox``). Production double-gated:
  ``WOOCOMMERCE_ENV=production`` + ``WOOCOMMERCE_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PUT) require ``WOOCOMMERCE_ALLOW_WRITE=1``.
* Secrets only from env: ``WOOCOMMERCE_URL``, ``WOOCOMMERCE_CONSUMER_KEY``,
  ``WOOCOMMERCE_CONSUMER_SECRET``.

Attribution: WooCommerce Python API wrapper — MIT, Copyright WooCommerce.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.woocommerce")

_REPO_URL = "https://github.com/woocommerce/wc-api-python"
_LICENSE = "MIT"
_PACKAGE = "woocommerce"
_WC_VERSION = "wc/v3"
_ENV_KEYS = ("WOOCOMMERCE_URL", "WOOCOMMERCE_CONSUMER_KEY",
             "WOOCOMMERCE_CONSUMER_SECRET", "WOOCOMMERCE_ENV",
             "WOOCOMMERCE_ALLOW_LIVE", "WOOCOMMERCE_ALLOW_WRITE")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        from woocommerce import API  # type: ignore
        return API
    except Exception:  # pragma: no cover
        return None


def is_woocommerce_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("WOOCOMMERCE_ENV") or "sandbox").strip().lower()
    url = (os.getenv("WOOCOMMERCE_URL") or "").strip()
    ck = (os.getenv("WOOCOMMERCE_CONSUMER_KEY") or "").strip()
    cs = (os.getenv("WOOCOMMERCE_CONSUMER_SECRET") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "WOOCOMMERCE_ENV must be 'sandbox' or 'production', got %r" % env}
    if not url or not ck or not cs:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set WOOCOMMERCE_URL, "
                          "WOOCOMMERCE_CONSUMER_KEY and WOOCOMMERCE_CONSUMER_SECRET")}
    if env == "production" and os.getenv("WOOCOMMERCE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production WooCommerce refused: set WOOCOMMERCE_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("WOOCOMMERCE_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set WOOCOMMERCE_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "url": url, "consumer_key": ck,
            "consumer_secret": cs}


def woocommerce_config_summary() -> dict[str, Any]:
    env = (os.getenv("WOOCOMMERCE_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "wc_version": _WC_VERSION,
        "ready": bool(state.get("ok")),
        "url_present": bool(os.getenv("WOOCOMMERCE_URL")),
        "consumer_key_present": bool(os.getenv("WOOCOMMERCE_CONSUMER_KEY")),
        "consumer_secret_present": bool(os.getenv("WOOCOMMERCE_CONSUMER_SECRET")),
        "live_gate": "WOOCOMMERCE_ALLOW_LIVE=1",
        "write_gate": "WOOCOMMERCE_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "woocommerce SDK not installed: pip install woocommerce==3.0.0"}
    state = _env_state()
    if not state.get("ok"):
        return None, dict(state)
    try:
        api = sdk(state["url"], state["consumer_key"], state["consumer_secret"],
                  version=_WC_VERSION, timeout=30)
        return api, {"ok": True, "env": state["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _request(method: str, endpoint: str, *, params: Mapping[str, Any] | None = None,
             data: Mapping[str, Any] | None = None, require_write: bool = False) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    if require_write:
        gate = _env_state(require_write=True)
        if not gate.get("ok"):
            return dict(gate)
    try:
        if method == "GET":
            response = client.get(endpoint, params=dict(params or {}))
        elif method == "POST":
            response = client.post(endpoint, data=dict(data or {}))
        elif method == "PUT":
            response = client.put(endpoint, data=dict(data or {}))
        else:
            return {"ok": False, "error": f"unsupported method {method!r}"}
    except Exception as exc:
        return {"ok": False, "env": info.get("env"),
                "error": f"{type(exc).__name__}: {exc}"}
    status = getattr(response, "status_code", None)
    try:
        payload = response.json()
    except Exception:
        payload = getattr(response, "text", "")
    out: dict[str, Any] = {"ok": bool(getattr(response, "ok", False)),
                           "status": status, "env": info.get("env"),
                           "data": payload}
    if not out["ok"]:
        out["error"] = f"HTTP {status}"
    return out


# --------------------------------------------------------------------------- #
# reads
# --------------------------------------------------------------------------- #
def woocommerce_list_products(per_page: int = 20, page: int = 1, search: str = "") -> dict[str, Any]:
    params: dict[str, Any] = {"per_page": int(per_page or 20), "page": int(page or 1)}
    if search:
        params["search"] = str(search)
    return _request("GET", "products", params=params)


def woocommerce_get_product(product_id: str) -> dict[str, Any]:
    product_id = str(product_id or "").strip()
    if not product_id:
        return {"ok": False, "error": "product_id is required"}
    return _request("GET", f"products/{product_id}")


def woocommerce_list_orders(per_page: int = 20, page: int = 1, status: str = "") -> dict[str, Any]:
    params: dict[str, Any] = {"per_page": int(per_page or 20), "page": int(page or 1)}
    if status:
        params["status"] = str(status)
    return _request("GET", "orders", params=params)


def woocommerce_get_order(order_id: str) -> dict[str, Any]:
    order_id = str(order_id or "").strip()
    if not order_id:
        return {"ok": False, "error": "order_id is required"}
    return _request("GET", f"orders/{order_id}")


def woocommerce_list_customers(per_page: int = 20, page: int = 1) -> dict[str, Any]:
    return _request("GET", "customers", params={"per_page": int(per_page or 20),
                                                "page": int(page or 1)})


def woocommerce_get_customer(customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return _request("GET", f"customers/{customer_id}")


def woocommerce_list_categories(per_page: int = 50) -> dict[str, Any]:
    return _request("GET", "products/categories", params={"per_page": int(per_page or 50)})


# --------------------------------------------------------------------------- #
# writes (gated)
# --------------------------------------------------------------------------- #
def woocommerce_create_product(data: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(data, Mapping):
        return {"ok": False, "error": "data must be a mapping"}
    return _request("POST", "products", data=dict(data), require_write=True)


def woocommerce_update_product(product_id: str, data: Mapping[str, Any]) -> dict[str, Any]:
    product_id = str(product_id or "").strip()
    if not product_id:
        return {"ok": False, "error": "product_id is required"}
    if not isinstance(data, Mapping):
        return {"ok": False, "error": "data must be a mapping"}
    return _request("PUT", f"products/{product_id}", data=dict(data), require_write=True)


def woocommerce_update_order(order_id: str, data: Mapping[str, Any]) -> dict[str, Any]:
    order_id = str(order_id or "").strip()
    if not order_id:
        return {"ok": False, "error": "order_id is required"}
    if not isinstance(data, Mapping):
        return {"ok": False, "error": "data must be a mapping"}
    return _request("PUT", f"orders/{order_id}", data=dict(data), require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def woocommerce_get_info() -> dict[str, Any]:
    return {
        "name": "WooCommerce",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_woocommerce_available(),
        "api_version": _WC_VERSION,
        "env_required": ["WOOCOMMERCE_URL", "WOOCOMMERCE_CONSUMER_KEY",
                         "WOOCOMMERCE_CONSUMER_SECRET"],
        "env_present": {
            "WOOCOMMERCE_URL": bool(os.getenv("WOOCOMMERCE_URL")),
            "WOOCOMMERCE_CONSUMER_KEY": bool(os.getenv("WOOCOMMERCE_CONSUMER_KEY")),
            "WOOCOMMERCE_CONSUMER_SECRET": bool(os.getenv("WOOCOMMERCE_CONSUMER_SECRET")),
        },
        "default_env": "sandbox",
        "live_gate": "WOOCOMMERCE_ENV=production + WOOCOMMERCE_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "WOOCOMMERCE_ALLOW_WRITE=1",
        "capabilities": [
            "is_woocommerce_available",
            "woocommerce_config_summary",
            "woocommerce_list_products",
            "woocommerce_get_product",
            "woocommerce_list_orders",
            "woocommerce_get_order",
            "woocommerce_list_customers",
            "woocommerce_get_customer",
            "woocommerce_list_categories",
            "woocommerce_create_product",
            "woocommerce_update_product",
            "woocommerce_update_order",
        ],
    }


__all__ = [
    "is_woocommerce_available",
    "woocommerce_get_info",
    "woocommerce_config_summary",
    "woocommerce_list_products",
    "woocommerce_get_product",
    "woocommerce_list_orders",
    "woocommerce_get_order",
    "woocommerce_list_customers",
    "woocommerce_get_customer",
    "woocommerce_list_categories",
    "woocommerce_create_product",
    "woocommerce_update_product",
    "woocommerce_update_order",
]
