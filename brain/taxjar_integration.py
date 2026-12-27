"""TaxJar integration for OKTIMAS — native REST client (API v2).

Official artefact
-----------------
* Repo   : https://github.com/taxjar/taxjar-python (MIT, verified 2026-12-19)
* API    : TaxJar API v2 — https://api.sandbox.taxjar.com/v2 (sandbox),
           https://api.taxjar.com/v2 (production)
* Auth   : `Authorization: Bearer <API_KEY>`

Why native (honest)
-------------------
The official Python SDK (`taxjar==2.0.1`) depends on `jsonobject`, a C
extension that fails to build on this Python 3.15 environment. TaxJar's API is
plain JSON REST, so this module implements the documented endpoints directly
(no SDK code copied; MIT facts + API shape only).

Endpoints implemented:
* GET  /categories
* GET  /rates/{zip}
* POST /taxes                     (tax calculation)
* POST /transactions/orders       (order create)
* GET  /transactions/orders       (list)
* GET  /transactions/orders/{id}
* POST /transactions/refunds
* GET  /customers

Safety
------
* Import never blocked; missing creds => clean `{"ok": False, ...}`.
* No network at import; no network in tests.
* Sandbox default (`TAXJAR_ENV=sandbox`). Production double-gated:
  `TAXJAR_ENV=production` + `TAXJAR_ALLOW_LIVE=1` (Tier 3).
* Write calls (POST) require `TAXJAR_ALLOW_WRITE=1`.
* API key only from env `TAXJAR_API_KEY`; never logged/returned.

Attribution: TaxJar API facts — MIT repo (no code copied).
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.taxjar")

_REPO_URL = "https://github.com/taxjar/taxjar-python"
_LICENSE = "MIT"
_BASE = {
    "sandbox": "https://api.sandbox.taxjar.com/v2",
    "production": "https://api.taxjar.com/v2",
}
_ENV_KEYS = ("TAXJAR_API_KEY", "TAXJAR_ENV", "TAXJAR_ALLOW_LIVE",
             "TAXJAR_ALLOW_WRITE")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_taxjar_available() -> bool:
    return _httpx() is not None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("TAXJAR_ENV") or "sandbox").strip().lower()
    key = (os.getenv("TAXJAR_API_KEY") or "").strip()
    if env not in _BASE:
        return {"ok": False, "env": env,
                "error": "TAXJAR_ENV must be 'sandbox' or 'production', got %r" % env}
    if not key:
        return {"ok": False, "env": env,
                "error": "missing credentials: set TAXJAR_API_KEY"}
    if env == "production" and os.getenv("TAXJAR_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production TaxJar refused: set TAXJAR_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("TAXJAR_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set TAXJAR_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "api_key": key, "base": _BASE[env]}


def taxjar_config_summary() -> dict[str, Any]:
    env = (os.getenv("TAXJAR_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "base_url": _BASE.get(env, ""),
        "ready": bool(state.get("ok")),
        "api_key_present": bool(os.getenv("TAXJAR_API_KEY")),
        "live_gate": "TAXJAR_ALLOW_LIVE=1",
        "write_gate": "TAXJAR_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
def _request(method: str, path: str, *, params: Mapping[str, Any] | None = None,
             body: Any = None, require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    state = _env_state(require_write=require_write)
    if not state.get("ok"):
        return dict(state)
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not path.startswith("/"):
        path = "/" + path
    url = state["base"] + path
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Authorization": f"Bearer {state['api_key']}",
               "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url, headers=headers,
                                      content=json.dumps(body) if body is not None else None)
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
# endpoints
# --------------------------------------------------------------------------- #
def taxjar_categories() -> dict[str, Any]:
    return _request("GET", "/categories")


def taxjar_rates_for_location(zip_code: str, country: str = "US",
                              state: str = "", city: str = "", amount: float | None = None) -> dict[str, Any]:
    zip_code = str(zip_code or "").strip()
    if not zip_code:
        return {"ok": False, "error": "zip_code is required"}
    params = {"country": country, "state": state, "city": city}
    if amount is not None:
        params["amount"] = amount
    return _request("GET", "/rates/" + quote(zip_code), params=params)


def taxjar_calculate_tax(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    return _request("POST", "/taxes", body=dict(payload), require_write=True)


def taxjar_create_order(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    return _request("POST", "/transactions/orders", body=dict(payload), require_write=True)


def taxjar_list_orders(params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _request("GET", "/transactions/orders", params=params)


def taxjar_get_order(transaction_id: str) -> dict[str, Any]:
    transaction_id = str(transaction_id or "").strip()
    if not transaction_id:
        return {"ok": False, "error": "transaction_id is required"}
    return _request("GET", "/transactions/orders/" + quote(transaction_id))


def taxjar_create_refund(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    return _request("POST", "/transactions/refunds", body=dict(payload), require_write=True)


def taxjar_list_customers() -> dict[str, Any]:
    return _request("GET", "/customers")


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def taxjar_get_info() -> dict[str, Any]:
    return {
        "name": "TaxJar",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "available": is_taxjar_available(),
        "base_urls": dict(_BASE),
        "env_required": ["TAXJAR_API_KEY"],
        "env_present": {"TAXJAR_API_KEY": bool(os.getenv("TAXJAR_API_KEY"))},
        "default_env": "sandbox",
        "live_gate": "TAXJAR_ENV=production + TAXJAR_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "TAXJAR_ALLOW_WRITE=1",
        "note": "Official Python SDK needs jsonobject (build fails on 3.15); native REST client used.",
        "capabilities": [
            "is_taxjar_available",
            "taxjar_config_summary",
            "taxjar_categories",
            "taxjar_rates_for_location",
            "taxjar_calculate_tax",
            "taxjar_create_order",
            "taxjar_list_orders",
            "taxjar_get_order",
            "taxjar_create_refund",
            "taxjar_list_customers",
        ],
    }


__all__ = [
    "is_taxjar_available",
    "taxjar_get_info",
    "taxjar_config_summary",
    "taxjar_categories",
    "taxjar_rates_for_location",
    "taxjar_calculate_tax",
    "taxjar_create_order",
    "taxjar_list_orders",
    "taxjar_get_order",
    "taxjar_create_refund",
    "taxjar_list_customers",
]
