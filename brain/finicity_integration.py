"""Finicity / Mastercard Open Banking (US) integration for OKTIMAS.

Official artefact
-----------------
* Repo   : https://github.com/Mastercard/open-banking-us-openapi
* License: Apache-2.0 (verified 2026-12-18)
* Content: OpenAPI 3.0.3 spec — 139 paths / 802 schemas; server
  ``https://api.finicity.com`` (Finicity is now part of Mastercard).
* Local copy: ``external_clones/mastercard__open-banking-us-openapi/``
  (+ JSON cache for fast load).

Auth (from the official spec)
-----------------------------
* ``POST /aggregation/v2/partners/authentication`` — body ``{partnerId,
  partnerSecret}``; header ``Finicity-App-Key``; response ``{token}``.
* Token ~2 hours; every call needs ``Finicity-App-Key`` +
  ``Finicity-App-Token`` headers.

Safety
------
* Import never blocked; missing spec/credentials => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``FINICITY_ENV=sandbox``). Production double-gated:
  ``FINICITY_ENV=production`` + ``FINICITY_ALLOW_LIVE=1``.
* Write/POST calls additionally require ``FINICITY_ALLOW_WRITE=1``
  (Connect link generation included).
* Secrets only from env: ``FINICITY_PARTNER_ID``, ``FINICITY_PARTNER_SECRET``,
  ``FINICITY_APP_KEY``; never logged.

Attribution: Mastercard Open Banking US OpenAPI — Apache-2.0,
Copyright Mastercard / Finicity.
"""

from __future__ import annotations

import copy
import glob
import json
import logging
import os
import time
from typing import Any, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.finicity")

_REPO_URL = "https://github.com/Mastercard/open-banking-us-openapi"
_LICENSE = "Apache-2.0"
_HOST = "https://api.finicity.com"
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SPEC_JSON_GLOB = os.path.join(_ROOT, "external_clones",
                               "mastercard__open-banking-us-openapi",
                               "*", "openbanking-us.json")
_SPEC_YAML_GLOB = os.path.join(_ROOT, "external_clones",
                               "mastercard__open-banking-us-openapi",
                               "*", "openbanking-us.yaml")
_ENV_KEYS = ("FINICITY_PARTNER_ID", "FINICITY_PARTNER_SECRET", "FINICITY_APP_KEY",
             "FINICITY_ENV", "FINICITY_ALLOW_LIVE", "FINICITY_ALLOW_WRITE")

_SPEC_CACHE: dict[str, Any] | None = None
_TOKEN_CACHE: dict[str, dict[str, Any]] = {}


# --------------------------------------------------------------------------- #
# spec loading
# --------------------------------------------------------------------------- #
def _spec_path() -> str | None:
    override = (os.getenv("FINICITY_SPEC_FILE") or "").strip()
    if override and os.path.isfile(override):
        return override
    for pattern in (_SPEC_JSON_GLOB, _SPEC_YAML_GLOB):
        hits = sorted(glob.glob(pattern))
        if hits:
            return hits[0]
    return None


def _load_spec() -> dict[str, Any] | None:
    global _SPEC_CACHE
    if _SPEC_CACHE is not None:
        return _SPEC_CACHE
    path = _spec_path()
    if not path:
        return None
    try:
        if path.lower().endswith(".json"):
            with open(path, encoding="utf-8") as fh:
                _SPEC_CACHE = json.load(fh)
        else:
            import yaml  # type: ignore

            with open(path, encoding="utf-8") as fh:
                _SPEC_CACHE = yaml.safe_load(fh)
        return _SPEC_CACHE
    except Exception:
        return None


def is_finicity_available() -> bool:
    return _load_spec() is not None


def finicity_spec_summary() -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False,
                "error": "Finicity spec not found (external_clones/mastercard__open-banking-us-openapi)"}
    components = spec.get("components") or {}
    return {
        "ok": True,
        "repo": _REPO_URL,
        "license": _LICENSE,
        "openapi": spec.get("openapi"),
        "title": (spec.get("info") or {}).get("title"),
        "server": ((spec.get("servers") or [{}])[0].get("url")),
        "paths": len(spec.get("paths") or {}),
        "schemas": len(components.get("schemas") or {}),
        "spec_file": _spec_path(),
    }


def finicity_endpoints(filter_text: str = "") -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "Finicity spec not found"}
    wanted = str(filter_text or "").lower()
    rows = []
    for path, item in (spec.get("paths") or {}).items():
        for method, operation in (item or {}).items():
            if method.lower() not in ("get", "post", "put", "delete", "patch"):
                continue
            row = {
                "path": path,
                "method": method.upper(),
                "operationId": (operation or {}).get("operationId", ""),
                "summary": (operation or {}).get("summary", ""),
            }
            if wanted and wanted not in (path + " " + row["operationId"] + " "
                                         + row["summary"]).lower():
                continue
            rows.append(row)
    return {"ok": True, "count": len(rows), "endpoints": rows}


def _resolve_refs(node: Any, spec: dict[str, Any], seen: tuple[str, ...] = ()) -> Any:
    if isinstance(node, dict):
        ref = node.get("$" + "ref")
        if isinstance(ref, str):
            if ref.startswith("#/") and ref not in seen:
                target: Any = spec
                for part in ref[2:].split("/"):
                    target = target.get(part, {}) if isinstance(target, dict) else {}
                if isinstance(target, dict):
                    merged = _resolve_refs(copy.deepcopy(target), spec, seen + (ref,))
                    extra = {k: v for k, v in node.items() if k != "$" + "ref"}
                    if extra:
                        merged.update(_resolve_refs(extra, spec, seen))
                    return merged
        return {key: _resolve_refs(value, spec, seen) for key, value in node.items()}
    if isinstance(node, list):
        return [_resolve_refs(item, spec, seen) for item in node]
    return node


def _json_schema(node: Any) -> Any:
    if isinstance(node, dict):
        out = {key: _json_schema(value) for key, value in node.items()
               if key not in ("readOnly", "writeOnly", "example", "xml", "deprecated")}
        if out.get("nullable") is True:
            out.pop("nullable", None)
            typ = out.get("type")
            if isinstance(typ, str):
                out["type"] = [typ, "null"]
        return out
    if isinstance(node, list):
        return [_json_schema(item) for item in node]
    return node


def finicity_schema(name: str) -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "Finicity spec not found"}
    schemas = (spec.get("components") or {}).get("schemas") or {}
    schema = schemas.get(str(name))
    if not isinstance(schema, dict):
        return {"ok": False, "error": f"unknown schema {name!r}",
                "available": sorted(schemas)[:50]}
    return {"ok": True, "schema": _resolve_refs(schema, spec)}


def finicity_validate(payload: Any, schema_name: str = "", path: str = "",
                      method: str = "POST") -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "Finicity spec not found"}
    schema: Any = None
    if schema_name:
        got = finicity_schema(schema_name)
        if not got.get("ok"):
            return got
        schema = got["schema"]
    elif path:
        operation = ((spec.get("paths") or {}).get(str(path)) or {}).get(
            str(method).lower(), {}) or {}
        body = _resolve_refs(operation.get("requestBody") or {}, spec)
        media = (body.get("content") or {}).get("application/json") or {}
        schema = media.get("schema")
        if not schema:
            return {"ok": False, "error": f"no JSON request schema for {method} {path}"}
    else:
        return {"ok": False, "error": "schema_name or path is required"}

    try:
        from jsonschema import Draft7Validator  # type: ignore

        validator = Draft7Validator(_json_schema(schema))
        errors = sorted(validator.iter_errors(payload), key=lambda e: list(e.path))
        return {"ok": True, "valid": not errors,
                "errors": [{"path": "/".join(str(p) for p in err.path),
                            "message": err.message} for err in errors[:25]]}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# environment / auth
# --------------------------------------------------------------------------- #
def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("FINICITY_ENV") or "sandbox").strip().lower()
    partner_id = (os.getenv("FINICITY_PARTNER_ID") or "").strip()
    partner_secret = (os.getenv("FINICITY_PARTNER_SECRET") or "").strip()
    app_key = (os.getenv("FINICITY_APP_KEY") or "").strip()

    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "FINICITY_ENV must be 'sandbox' or 'production', got %r" % env}
    if not partner_id or not partner_secret or not app_key:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set FINICITY_PARTNER_ID, "
                          "FINICITY_PARTNER_SECRET and FINICITY_APP_KEY")}
    if env == "production" and os.getenv("FINICITY_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Finicity refused: set FINICITY_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("FINICITY_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set FINICITY_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "partner_id": partner_id,
            "partner_secret": partner_secret, "app_key": app_key}


def finicity_config_summary() -> dict[str, Any]:
    env = (os.getenv("FINICITY_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "host": _HOST,
        "spec_present": _spec_path() is not None,
        "ready": bool(state.get("ok")),
        "partner_id_present": bool(os.getenv("FINICITY_PARTNER_ID")),
        "partner_secret_present": bool(os.getenv("FINICITY_PARTNER_SECRET")),
        "app_key_present": bool(os.getenv("FINICITY_APP_KEY")),
        "live_gate": "FINICITY_ALLOW_LIVE=1",
        "write_gate": "FINICITY_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _request(method: str, url: str, *, headers: Mapping[str, str] | None = None,
             params: Mapping[str, Any] | None = None,
             json_body: Any = None) -> dict[str, Any]:
    try:
        import httpx  # type: ignore

        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url, headers=dict(headers or {}),
                                      params=dict(params or {}), json=json_body)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        payload: Any = response.json()
    except Exception:
        payload = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "data": payload}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


def finicity_auth_token() -> dict[str, Any]:
    """POST /aggregation/v2/partners/authentication (cached in memory ~90 min)."""
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    cache_key = state["partner_id"]
    cached = _TOKEN_CACHE.get(cache_key)
    if cached and cached.get("expires_at", 0) > time.time() + 60:
        return {"ok": True, "env": state["env"], "token": cached["token"], "cached": True}

    out = _request("POST", _HOST + "/aggregation/v2/partners/authentication",
                   headers={"Finicity-App-Key": state["app_key"],
                            "Content-Type": "application/json",
                            "Accept": "application/json"},
                   json_body={"partnerId": state["partner_id"],
                              "partnerSecret": state["partner_secret"]})
    if not out.get("ok"):
        return out
    token = (out.get("data") or {}).get("token")
    if not token:
        return {"ok": False, "error": "no token in Finicity response",
                "status": out.get("status")}
    _TOKEN_CACHE[cache_key] = {"token": token, "expires_at": time.time() + 90 * 60}
    return {"ok": True, "env": state["env"], "token": token, "cached": False}


def finicity_clear_token_cache() -> dict[str, Any]:
    _TOKEN_CACHE.clear()
    return {"ok": True, "cleared": True}


def _api_call(method: str, path: str, *, token: str = "",
              params: Mapping[str, Any] | None = None, json_body: Any = None,
              require_write: bool = False) -> dict[str, Any]:
    state = _env_state(require_write=require_write or method.upper() == "POST")
    if not state.get("ok"):
        return dict(state)
    token = str(token or "").strip()
    if not token:
        got = finicity_auth_token()
        if not got.get("ok"):
            return got
        token = got["token"]
    url = _HOST + str(path)
    headers = {
        "Finicity-App-Key": state["app_key"],
        "Finicity-App-Token": token,
        "Accept": "application/json",
    }
    if json_body is not None:
        headers["Content-Type"] = "application/json"
    return _request(method, url, headers=headers, params=params, json_body=json_body)


def finicity_api_get(path: str, token: str = "",
                     params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not path.startswith("/"):
        path = "/" + path
    return _api_call("GET", path, token=token, params=params)


def finicity_api_post(path: str, token: str = "", json_body: Any = None) -> dict[str, Any]:
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not path.startswith("/"):
        path = "/" + path
    return _api_call("POST", path, token=token, json_body=json_body, require_write=True)


# --------------------------------------------------------------------------- #
# read helpers (documented Finicity paths)
# --------------------------------------------------------------------------- #
def finicity_list_active_customers(token: str = "") -> dict[str, Any]:
    return finicity_api_get("/aggregation/v2/customers/active", token)


def finicity_get_customer_accounts(token: str, customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return finicity_api_get(f"/aggregation/v2/customers/{customer_id}/accounts", token)


def finicity_get_account(token: str, customer_id: str, account_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    account_id = str(account_id or "").strip()
    if not customer_id or not account_id:
        return {"ok": False, "error": "customer_id and account_id are required"}
    return finicity_api_get(
        f"/aggregation/v2/customers/{customer_id}/accounts/{account_id}", token)


def finicity_get_customer_transactions(token: str, customer_id: str,
                                       params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return finicity_api_get(
        f"/aggregation/v3/customers/{customer_id}/transactions", token, params)


def finicity_generate_connect_link(payload: Mapping[str, Any],
                                   token: str = "") -> dict[str, Any]:
    """POST /connect/v2/generate → Connect URL (write gate)."""
    if not isinstance(payload, Mapping):
        return {"ok": False, "error": "payload must be a mapping"}
    return finicity_api_post("/connect/v2/generate", token, dict(payload))


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def finicity_get_info() -> dict[str, Any]:
    summary = finicity_spec_summary()
    return {
        "name": "Finicity (Mastercard Open Banking US)",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "available": is_finicity_available(),
        "spec": {key: summary.get(key) for key in
                 ("openapi", "title", "server", "paths", "schemas", "spec_file", "error")},
        "host": _HOST,
        "env_required": ["FINICITY_PARTNER_ID", "FINICITY_PARTNER_SECRET",
                         "FINICITY_APP_KEY"],
        "default_env": "sandbox",
        "live_gate": "FINICITY_ENV=production + FINICITY_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "FINICITY_ALLOW_WRITE=1",
        "capabilities": [
            "is_finicity_available",
            "finicity_spec_summary",
            "finicity_endpoints",
            "finicity_schema",
            "finicity_validate",
            "finicity_config_summary",
            "finicity_auth_token",
            "finicity_clear_token_cache",
            "finicity_api_get",
            "finicity_api_post",
            "finicity_list_active_customers",
            "finicity_get_customer_accounts",
            "finicity_get_account",
            "finicity_get_customer_transactions",
            "finicity_generate_connect_link",
        ],
    }


__all__ = [
    "is_finicity_available",
    "finicity_get_info",
    "finicity_config_summary",
    "finicity_spec_summary",
    "finicity_endpoints",
    "finicity_schema",
    "finicity_validate",
    "finicity_auth_token",
    "finicity_clear_token_cache",
    "finicity_api_get",
    "finicity_api_post",
    "finicity_list_active_customers",
    "finicity_get_customer_accounts",
    "finicity_get_account",
    "finicity_get_customer_transactions",
    "finicity_generate_connect_link",
]
