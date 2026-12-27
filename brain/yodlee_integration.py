"""Yodlee integration for OKTIMAS — real Yodlee Core API client (v1.1).

Official artefact
-----------------
* Repo   : https://github.com/yodlee/OpenAPI
* License: MIT (LICENSE verified 2026-12-10)
* Content: Swagger 2.0 spec for Yodlee Core APIs — 70 paths / 267 definitions.
  Local copy: ``external_clones/yodlee__OpenAPI/`` (JSON cache for fast load).

Auth (from the official spec, ``POST /auth/token``)
---------------------------------------------------
* client credential auth: form fields ``clientId`` + ``secret``
* optional ``loginName`` for a user-scoped token
* header on every call: ``Api-Version: 1.1``

Base URLs (Yodlee documented; override with ``YODLEE_BASE_URL``)
----------------------------------------------------------------
* sandbox   : https://sandbox.api.yodlee.com/ysl
* production: https://api.yodlee.com/ysl

Safety
------
* Import never blocked; missing spec/creds => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``YODLEE_ENV=sandbox``). Production double-gated:
  ``YODLEE_ENV=production`` + ``YODLEE_ALLOW_LIVE=1``.
* Secrets only from env: ``YODLEE_CLIENT_ID``, ``YODLEE_SECRET``; never logged.
* Read-only helpers only (no account mutation endpoints in this module).

Attribution: Yodlee OpenAPI — MIT, Copyright Yodlee/Envestnet.
"""

from __future__ import annotations

import copy
import glob
import json
import logging
import os
from typing import Any, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.yodlee")

_REPO_URL = "https://github.com/yodlee/OpenAPI"
_LICENSE = "MIT"
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SPEC_JSON_GLOB = os.path.join(_ROOT, "external_clones", "yodlee__OpenAPI", "*",
                               "yodlee_core_api.json")
_SPEC_YAML_GLOB = os.path.join(_ROOT, "external_clones", "yodlee__OpenAPI", "*",
                               "swagger.yaml")

_BASE = {
    "sandbox": "https://sandbox.api.yodlee.com/ysl",
    "production": "https://api.yodlee.com/ysl",
}
_ENV_KEYS = ("YODLEE_CLIENT_ID", "YODLEE_SECRET", "YODLEE_ENV",
             "YODLEE_ALLOW_LIVE", "YODLEE_BASE_URL")

_SPEC_CACHE: dict[str, Any] | None = None


# --------------------------------------------------------------------------- #
# spec loading (JSON first, YAML fallback)
# --------------------------------------------------------------------------- #
def _spec_path() -> str | None:
    override = (os.getenv("YODLEE_SPEC_FILE") or "").strip()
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


def is_yodlee_available() -> bool:
    """True when the official Yodlee spec is present and loadable."""
    return _load_spec() is not None


def yodlee_spec_summary() -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False,
                "error": "Yodlee spec not found (external_clones/yodlee__OpenAPI)"}
    return {
        "ok": True,
        "repo": _REPO_URL,
        "license": _LICENSE,
        "swagger": spec.get("swagger"),
        "title": (spec.get("info") or {}).get("title"),
        "paths": len(spec.get("paths") or {}),
        "definitions": len(spec.get("definitions") or {}),
        "spec_file": _spec_path(),
    }


def yodlee_endpoints(filter_text: str = "") -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "Yodlee spec not found"}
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
        if "$ref" in node and isinstance(node["$ref"], str):
            ref = node["$ref"]
            if ref.startswith("#/") and ref not in seen:
                target: Any = spec
                for part in ref[2:].split("/"):
                    target = target.get(part, {}) if isinstance(target, dict) else {}
                if isinstance(target, dict):
                    merged = _resolve_refs(copy.deepcopy(target), spec, seen + (ref,))
                    extra = {k: v for k, v in node.items() if k != "$ref"}
                    if extra:
                        merged.update(_resolve_refs(extra, spec, seen))
                    return merged
        return {key: _resolve_refs(value, spec, seen) for key, value in node.items()}
    if isinstance(node, list):
        return [_resolve_refs(item, spec, seen) for item in node]
    return node


def _json_schema(node: Any) -> Any:
    if isinstance(node, dict):
        return {key: _json_schema(value) for key, value in node.items()
                if key not in ("readOnly", "example", "xml", "externalDocs")}
    if isinstance(node, list):
        return [_json_schema(item) for item in node]
    return node


def yodlee_schema(name: str) -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "Yodlee spec not found"}
    definitions = spec.get("definitions") or {}
    schema = definitions.get(str(name))
    if not isinstance(schema, dict):
        return {"ok": False, "error": f"unknown schema {name!r}",
                "available": sorted(definitions)[:50]}
    return {"ok": True, "schema": _resolve_refs(schema, spec)}


def yodlee_validate(payload: Any, schema_name: str = "", path: str = "",
                    method: str = "POST") -> dict[str, Any]:
    """Validate payload against a Yodlee definition or an operation body schema."""
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "Yodlee spec not found"}
    schema: Any = None
    if schema_name:
        got = yodlee_schema(schema_name)
        if not got.get("ok"):
            return got
        schema = got["schema"]
    elif path:
        operation = ((spec.get("paths") or {}).get(str(path)) or {}).get(
            str(method).lower(), {}) or {}
        body = None
        for param in operation.get("parameters", []) or []:
            if param.get("in") == "body":
                body = param.get("schema")
                break
        if not body:
            return {"ok": False, "error": f"no body schema for {method} {path}"}
        schema = _resolve_refs(body, spec)
    else:
        return {"ok": False, "error": "schema_name or path is required"}

    try:
        from jsonschema import Draft7Validator  # type: ignore

        validator = Draft7Validator(_json_schema(schema))
        errors = sorted(validator.iter_errors(payload), key=lambda e: list(e.path))
        rows = [{"path": "/".join(str(p) for p in err.path),
                 "message": err.message} for err in errors[:25]]
        return {"ok": True, "valid": not rows, "errors": rows}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# environment / HTTP
# --------------------------------------------------------------------------- #
def _env_state() -> dict[str, Any]:
    env = (os.getenv("YODLEE_ENV") or "sandbox").strip().lower()
    client_id = (os.getenv("YODLEE_CLIENT_ID") or "").strip()
    secret = (os.getenv("YODLEE_SECRET") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "YODLEE_ENV must be 'sandbox' or 'production', got %r" % env}
    if not client_id or not secret:
        return {"ok": False, "env": env,
                "error": "missing credentials: set YODLEE_CLIENT_ID and YODLEE_SECRET"}
    if env == "production" and os.getenv("YODLEE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Yodlee refused: set YODLEE_ALLOW_LIVE=1 (Tier 3)"}
    return {"ok": True, "env": env, "client_id": client_id, "secret": secret}


def _base_url(env: str) -> str:
    return (os.getenv("YODLEE_BASE_URL") or _BASE.get(env) or _BASE["sandbox"]).rstrip("/")


def yodlee_config_summary() -> dict[str, Any]:
    env = (os.getenv("YODLEE_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "base_url": _base_url(env if env in _BASE else "sandbox"),
        "spec_present": _spec_path() is not None,
        "ready": bool(state.get("ok")),
        "client_id_present": bool(os.getenv("YODLEE_CLIENT_ID")),
        "secret_present": bool(os.getenv("YODLEE_SECRET")),
        "live_gate": "YODLEE_ALLOW_LIVE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _request(method: str, url: str, *, headers: Mapping[str, str] | None = None,
             data: Mapping[str, Any] | None = None) -> dict[str, Any]:
    try:
        import httpx  # type: ignore

        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(method, url, headers=dict(headers or {}),
                                      data=dict(data or {}))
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


# --------------------------------------------------------------------------- #
# auth + reads
# --------------------------------------------------------------------------- #
def yodlee_auth_token(client_id: str = "", secret: str = "", login_name: str = "") -> dict[str, Any]:
    """POST /auth/token (client credentials; optional loginName user scope)."""
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    client_id = str(client_id or state["client_id"]).strip()
    secret = str(secret or state["secret"]).strip()
    form = {"clientId": client_id, "secret": secret}
    if login_name:
        form["loginName"] = str(login_name)
    out = _request("POST", _base_url(state["env"]) + "/auth/token", data=form,
                   headers={"Api-Version": "1.1",
                            "Content-Type": "application/x-www-form-urlencoded"})
    if not out.get("ok"):
        return out
    payload = out.get("data") or {}
    token = (payload.get("token") or {}).get("accessToken")
    if not token:
        return {"ok": False, "error": "no accessToken in Yodlee response",
                "status": out.get("status")}
    return {"ok": True, "env": state["env"], "access_token": token,
            "issued_at": (payload.get("token") or {}).get("issuedAt")}


def yodlee_api_get(path: str, access_token: str,
                   params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    token = str(access_token or "").strip()
    path = str(path or "").strip()
    if not token:
        return {"ok": False, "error": "access_token is required"}
    if not path:
        return {"ok": False, "error": "path is required"}
    env = (os.getenv("YODLEE_ENV") or "sandbox").strip().lower()
    if env not in _BASE:
        return {"ok": False, "error": "invalid YODLEE_ENV"}
    if not path.startswith("/"):
        path = "/" + path
    url = _base_url(env) + path
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            url += ("&" if "?" in url else "?") + urlencode(clean)
    return _request("GET", url, headers={"Api-Version": "1.1",
                                         "Accept": "application/json",
                                         "Authorization": f"Bearer {token}"})


def yodlee_get_user(access_token: str) -> dict[str, Any]:
    return yodlee_api_get("/user", access_token)


def yodlee_get_accounts(access_token: str) -> dict[str, Any]:
    return yodlee_api_get("/accounts", access_token)


def yodlee_get_transactions(access_token: str, account_id: str = "",
                            from_date: str = "", to_date: str = "",
                            top: int = 100) -> dict[str, Any]:
    params: dict[str, Any] = {"top": int(top or 100)}
    if account_id:
        params["accountId"] = str(account_id)
    if from_date:
        params["fromDate"] = str(from_date)
    if to_date:
        params["toDate"] = str(to_date)
    return yodlee_api_get("/transactions", access_token, params)


def yodlee_get_holdings(access_token: str, account_id: str = "") -> dict[str, Any]:
    params = {"accountId": account_id} if account_id else None
    return yodlee_api_get("/holdings", access_token, params)


def yodlee_get_providers(access_token: str, top: int = 100) -> dict[str, Any]:
    return yodlee_api_get("/providers", access_token, {"top": int(top or 100)})


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def yodlee_get_info() -> dict[str, Any]:
    summary = yodlee_spec_summary()
    return {
        "name": "Yodlee (Envestnet)",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "available": is_yodlee_available(),
        "spec": {key: summary.get(key) for key in
                 ("swagger", "title", "paths", "definitions", "spec_file", "error")},
        "base_urls": dict(_BASE),
        "env_required": ["YODLEE_CLIENT_ID", "YODLEE_SECRET"],
        "default_env": "sandbox",
        "live_gate": "YODLEE_ENV=production + YODLEE_ALLOW_LIVE=1 (Tier 3)",
        "auth": "POST /auth/token (clientId + secret, optional loginName)",
        "capabilities": [
            "is_yodlee_available",
            "yodlee_spec_summary",
            "yodlee_endpoints",
            "yodlee_schema",
            "yodlee_validate",
            "yodlee_config_summary",
            "yodlee_auth_token",
            "yodlee_api_get",
            "yodlee_get_user",
            "yodlee_get_accounts",
            "yodlee_get_transactions",
            "yodlee_get_holdings",
            "yodlee_get_providers",
        ],
    }


__all__ = [
    "is_yodlee_available",
    "yodlee_get_info",
    "yodlee_config_summary",
    "yodlee_spec_summary",
    "yodlee_endpoints",
    "yodlee_schema",
    "yodlee_validate",
    "yodlee_auth_token",
    "yodlee_api_get",
    "yodlee_get_user",
    "yodlee_get_accounts",
    "yodlee_get_transactions",
    "yodlee_get_holdings",
    "yodlee_get_providers",
]
