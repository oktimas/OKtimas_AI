"""Open Banking UK (OBIE) integration for OKTIMAS.

Official artefact
-----------------
* Repo   : https://github.com/OpenBankingUK/directory-api-specs
* License: MIT (LICENSE file verified 2026-12-10) — copied into
  ``external_clones/openbankinguk__directory-api-specs`` with attribution.
* Content: OpenAPI 3.0 swagger for the OBIE **Directory API**
  (19 paths / 48 schemas) — machine-readable, so OKTIMAS can validate
  payloads and list the standard's endpoints offline.

Plus a native **FAPI request client** for the UK Open Banking Read/Write
(AISP/PISP) APIs. Those APIs are ASPSP-hosted, require mTLS certificates and
OAuth2 bearer tokens; this module therefore takes ``base_url`` explicitly and
reads certificate/key paths from env. No official Python SDK exists for them
(the OBIE publishes specs + conformance suite, not a Python client), so this
is a clean-room client built from the public standard's paths/headers.

Safety
------
* Import never blocked; missing spec/package => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox is the default (``OB_UK_ENV=sandbox``). Production is double-gated:
  ``OB_UK_ENV=production`` + ``OB_UK_ALLOW_LIVE=1``.
* Payment initiation in production additionally requires
  ``OB_UK_ALLOW_PAYMENTS=1`` (Tier 3 real money rail).
* Tokens/certs come only from env/args; never logged or returned.

Attribution: OBIE Directory API specifications — MIT, Copyright Open Banking
Limited. No upstream source code copied besides the MIT-licensed spec file.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import uuid
from typing import Any, Iterable, Mapping

_logger = logging.getLogger("oktimas.openbanking_uk")

_REPO_URL = "https://github.com/OpenBankingUK/directory-api-specs"
_LICENSE = "MIT"
_SPEC_CANDIDATES = (
    # plain clone (git clone <repo> external_clones/openbankinguk__directory-api-specs)
    os.path.join("external_clones", "openbankinguk__directory-api-specs",
                 "directory-api-swagger.yaml"),
    os.path.join("external_clones", "openbankinguk__directory-api-specs",
                 "directory-api-specs-master", "directory-api-swagger.yaml"),
    os.path.join("external_clones", "openbankinguk__directory-api-specs",
                 "directory-api-specs-main", "directory-api-swagger.yaml"),
)
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_AISP = "/open-banking/v3.1/aisp"
_PISP = "/open-banking/v3.1/pisp"


# --------------------------------------------------------------------------- #
# availability / spec loading
# --------------------------------------------------------------------------- #
def _spec_path() -> str | None:
    override = (os.getenv("OB_UK_SPEC_FILE") or "").strip()
    if override and os.path.isfile(override):
        return override
    for rel in _SPEC_CANDIDATES:
        path = os.path.join(_ROOT, rel)
        if os.path.isfile(path):
            return path
    return None


_SPEC_CACHE: dict[str, Any] | None = None


def _load_spec() -> dict[str, Any] | None:
    global _SPEC_CACHE
    if _SPEC_CACHE is not None:
        return _SPEC_CACHE
    path = _spec_path()
    if not path:
        return None
    try:
        import yaml  # type: ignore

        with open(path, encoding="utf-8") as fh:
            _SPEC_CACHE = yaml.safe_load(fh) or {}
        return _SPEC_CACHE
    except Exception:
        return None


def is_openbanking_uk_available() -> bool:
    """True when the official spec file is present and parsable."""
    return _load_spec() is not None


# --------------------------------------------------------------------------- #
# spec introspection
# --------------------------------------------------------------------------- #
def ob_uk_spec_summary() -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False,
                "error": "OBIE spec not found (expected external_clones/openbankinguk__directory-api-specs)"}
    schemas = spec.get("components", {}).get("schemas", {}) or {}
    return {
        "ok": True,
        "repo": _REPO_URL,
        "license": _LICENSE,
        "openapi": spec.get("openapi"),
        "title": (spec.get("info") or {}).get("title"),
        "paths": len(spec.get("paths") or {}),
        "schemas": len(schemas),
        "spec_file": _spec_path(),
    }


def ob_uk_endpoints(filter_text: str = "") -> dict[str, Any]:
    """List Directory API endpoints (path, method, operationId, summary)."""
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "OBIE spec not found"}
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
    """Inline local ``$ref`` pointers (cycle-safe, shallow copy)."""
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
    """Best-effort OpenAPI-3.0 → JSON-Schema (nullable, readOnly, etc.)."""
    if isinstance(node, dict):
        out = {key: _json_schema(value) for key, value in node.items()
               if key not in ("discriminator", "example", "xml", "readOnly",
                              "writeOnly", "deprecated")}
        if out.get("nullable") is True:
            out.pop("nullable", None)
            typ = out.get("type")
            if isinstance(typ, str):
                out["type"] = [typ, "null"]
        return out
    if isinstance(node, list):
        return [_json_schema(item) for item in node]
    return node


def ob_uk_schema(name: str) -> dict[str, Any]:
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "OBIE spec not found"}
    schemas = spec.get("components", {}).get("schemas", {}) or {}
    schema = schemas.get(str(name))
    if not isinstance(schema, dict):
        return {"ok": False, "error": f"unknown schema {name!r}",
                "available": sorted(schemas)[:50]}
    return {"ok": True, "schema": _resolve_refs(schema, spec)}


def ob_uk_validate(payload: Any, schema_name: str = "", path: str = "",
                   method: str = "POST") -> dict[str, Any]:
    """Validate a payload against an OBIE schema (offline, jsonschema)."""
    spec = _load_spec()
    if spec is None:
        return {"ok": False, "error": "OBIE spec not found"}
    schema: Any = None
    if schema_name:
        got = ob_uk_schema(schema_name)
        if not got.get("ok"):
            return got
        schema = got["schema"]
    elif path:
        item = (spec.get("paths") or {}).get(str(path), {})
        operation = item.get(str(method).lower(), {}) or {}
        body = operation.get("requestBody", {}).get("content", {})
        media = body.get("application/json") or {}
        ref = media.get("schema")
        if not ref:
            return {"ok": False, "error": f"no request schema for {method} {path}"}
        schema = _resolve_refs(ref, spec)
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
# FAPI request building
# --------------------------------------------------------------------------- #
def ob_uk_fapi_headers(financial_id: str = "", interaction_id: str | None = None,
                       customer_ip: str = "", extra: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Build the mandatory OBIE/FAPI headers (pure function)."""
    financial_id = str(financial_id or os.getenv("OB_UK_FINANCIAL_ID") or "").strip()
    if not financial_id:
        return {"ok": False, "error": "financial_id required (arg or OB_UK_FINANCIAL_ID)"}
    headers = {
        "Accept": "application/json; charset=utf-8",
        "x-fapi-financial-id": financial_id,
        "x-fapi-interaction-id": str(interaction_id or uuid.uuid4()),
    }
    if customer_ip:
        headers["x-fapi-customer-ip-address"] = str(customer_ip)
    for key, value in dict(extra or {}).items():
        headers[str(key)] = str(value)
    return {"ok": True, "headers": headers}


def _env_state() -> dict[str, Any]:
    env = (os.getenv("OB_UK_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "OB_UK_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("OB_UK_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": ("production Open Banking refused: set OB_UK_ALLOW_LIVE=1 "
                          "(Tier 3 live banking gate; sandbox is the default)")}
    return {"ok": True, "env": env}


def openbanking_uk_config_summary() -> dict[str, Any]:
    env = (os.getenv("OB_UK_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "spec_present": _spec_path() is not None,
        "financial_id_present": bool(os.getenv("OB_UK_FINANCIAL_ID")),
        "mutual_tls_cert": bool(os.getenv("OB_UK_CERT_FILE")),
        "mutual_tls_key": bool(os.getenv("OB_UK_KEY_FILE")),
        "live_gate": "OB_UK_ALLOW_LIVE=1",
        "payments_gate": "OB_UK_ALLOW_PAYMENTS=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _request(method: str, base_url: str, path: str, *, access_token: str,
             financial_id: str = "", headers: Mapping[str, str] | None = None,
             params: Mapping[str, Any] | None = None, json_body: Any = None,
             idempotency_key: str = "") -> dict[str, Any]:
    base_url = str(base_url or "").strip().rstrip("/")
    token = str(access_token or "").strip()
    if not base_url:
        return {"ok": False, "error": "base_url is required (ASPSP/Directory base URL)"}
    if not token:
        return {"ok": False, "error": "access_token is required"}
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    built = ob_uk_fapi_headers(financial_id, extra=headers)
    if not built.get("ok"):
        return built
    try:
        import httpx  # type: ignore

        fapi = built["headers"]
        fapi["Authorization"] = f"Bearer {token}"
        if json_body is not None:
            fapi["Content-Type"] = "application/json"
        if idempotency_key:
            fapi["x-idempotency-key"] = str(idempotency_key)

        cert = None
        cert_file = (os.getenv("OB_UK_CERT_FILE") or "").strip()
        key_file = (os.getenv("OB_UK_KEY_FILE") or "").strip()
        if cert_file and key_file:
            cert = (cert_file, key_file)
        ca_file = (os.getenv("OB_UK_CA_FILE") or "").strip() or True

        with httpx.Client(timeout=30.0, cert=cert, verify=ca_file,
                          follow_redirects=False) as client:
            response = client.request(method, base_url + str(path),
                                      headers=fapi, params=dict(params or {}),
                                      json=json_body if json_body is not None else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        payload: Any = response.json()
    except Exception:
        payload = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": state["env"], "data": payload}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# AISP (account information)
# --------------------------------------------------------------------------- #
def ob_uk_aisp_accounts(base_url: str, access_token: str, financial_id: str = "",
                        account_id: str = "") -> dict[str, Any]:
    path = f"{_AISP}/accounts/{account_id}" if account_id else f"{_AISP}/accounts"
    return _request("GET", base_url, path, access_token=access_token,
                    financial_id=financial_id)


def ob_uk_aisp_balance(base_url: str, access_token: str, account_id: str,
                       financial_id: str = "") -> dict[str, Any]:
    account_id = str(account_id or "").strip()
    if not account_id:
        return {"ok": False, "error": "account_id is required"}
    return _request("GET", base_url, f"{_AISP}/accounts/{account_id}/balances",
                    access_token=access_token, financial_id=financial_id)


def ob_uk_aisp_transactions(base_url: str, access_token: str, account_id: str,
                            financial_id: str = "", from_booking_date: str = "",
                            to_booking_date: str = "") -> dict[str, Any]:
    account_id = str(account_id or "").strip()
    if not account_id:
        return {"ok": False, "error": "account_id is required"}
    params = {}
    if from_booking_date:
        params["fromBookingDateTime"] = str(from_booking_date)
    if to_booking_date:
        params["toBookingDateTime"] = str(to_booking_date)
    return _request("GET", base_url, f"{_AISP}/accounts/{account_id}/transactions",
                    access_token=access_token, financial_id=financial_id, params=params)


def ob_uk_aisp_beneficiaries(base_url: str, access_token: str, account_id: str,
                             financial_id: str = "") -> dict[str, Any]:
    account_id = str(account_id or "").strip()
    if not account_id:
        return {"ok": False, "error": "account_id is required"}
    return _request("GET", base_url, f"{_AISP}/accounts/{account_id}/beneficiaries",
                    access_token=access_token, financial_id=financial_id)


def ob_uk_aisp_direct_debits(base_url: str, access_token: str, account_id: str,
                             financial_id: str = "") -> dict[str, Any]:
    account_id = str(account_id or "").strip()
    if not account_id:
        return {"ok": False, "error": "account_id is required"}
    return _request("GET", base_url, f"{_AISP}/accounts/{account_id}/direct-debits",
                    access_token=access_token, financial_id=financial_id)


def ob_uk_aisp_standing_orders(base_url: str, access_token: str, account_id: str,
                               financial_id: str = "") -> dict[str, Any]:
    account_id = str(account_id or "").strip()
    if not account_id:
        return {"ok": False, "error": "account_id is required"}
    return _request("GET", base_url, f"{_AISP}/accounts/{account_id}/standing-orders",
                    access_token=access_token, financial_id=financial_id)


# --------------------------------------------------------------------------- #
# PISP (payments, Tier 3)
# --------------------------------------------------------------------------- #
def ob_uk_pisp_domestic_payment(base_url: str, access_token: str, payment: Mapping[str, Any],
                                financial_id: str = "",
                                idempotency_key: str = "") -> dict[str, Any]:
    """Initiate a domestic payment (production requires OB_UK_ALLOW_PAYMENTS=1)."""
    if not isinstance(payment, Mapping):
        return {"ok": False, "error": "payment must be a mapping"}
    state = _env_state()
    if not state.get("ok"):
        return dict(state)
    if state["env"] == "production" and os.getenv("OB_UK_ALLOW_PAYMENTS") != "1":
        return {"ok": False, "tier": 3, "env": "production",
                "error": "production payments refused: set OB_UK_ALLOW_PAYMENTS=1"}
    idem = str(idempotency_key or uuid.uuid4())
    return _request("POST", base_url, f"{_PISP}/domestic-payments",
                    access_token=access_token, financial_id=financial_id,
                    json_body=payment, idempotency_key=idem)


def ob_uk_pisp_payment_status(base_url: str, access_token: str, payment_id: str,
                              financial_id: str = "") -> dict[str, Any]:
    payment_id = str(payment_id or "").strip()
    if not payment_id:
        return {"ok": False, "error": "payment_id is required"}
    return _request("GET", base_url, f"{_PISP}/domestic-payments/{payment_id}",
                    access_token=access_token, financial_id=financial_id)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def openbanking_uk_get_info() -> dict[str, Any]:
    summary = ob_uk_spec_summary()
    return {
        "name": "Open Banking UK (OBIE)",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "available": is_openbanking_uk_available(),
        "spec": {key: summary.get(key) for key in
                 ("openapi", "title", "paths", "schemas", "spec_file", "error")},
        "env_required": ["OB_UK_FINANCIAL_ID", "OB_UK_CERT_FILE", "OB_UK_KEY_FILE"],
        "default_env": "sandbox",
        "live_gate": "OB_UK_ENV=production + OB_UK_ALLOW_LIVE=1 (Tier 3)",
        "payments_gate": "production payments need OB_UK_ALLOW_PAYMENTS=1",
        "capabilities": [
            "is_openbanking_uk_available",
            "ob_uk_spec_summary",
            "ob_uk_endpoints",
            "ob_uk_schema",
            "ob_uk_validate",
            "ob_uk_fapi_headers",
            "ob_uk_aisp_accounts",
            "ob_uk_aisp_balance",
            "ob_uk_aisp_transactions",
            "ob_uk_aisp_beneficiaries",
            "ob_uk_aisp_direct_debits",
            "ob_uk_aisp_standing_orders",
            "ob_uk_pisp_domestic_payment",
            "ob_uk_pisp_payment_status",
            "openbanking_uk_config_summary",
        ],
    }


__all__ = [
    "is_openbanking_uk_available",
    "openbanking_uk_get_info",
    "openbanking_uk_config_summary",
    "ob_uk_spec_summary",
    "ob_uk_endpoints",
    "ob_uk_schema",
    "ob_uk_validate",
    "ob_uk_fapi_headers",
    "ob_uk_aisp_accounts",
    "ob_uk_aisp_balance",
    "ob_uk_aisp_transactions",
    "ob_uk_aisp_beneficiaries",
    "ob_uk_aisp_direct_debits",
    "ob_uk_aisp_standing_orders",
    "ob_uk_pisp_domestic_payment",
    "ob_uk_pisp_payment_status",
]

if is_openbanking_uk_available():
    _logger.info("OBIE integration loaded (spec parsed)")
else:
    _logger.debug("OBIE spec missing - integration is a safe no-op")
