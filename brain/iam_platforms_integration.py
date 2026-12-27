"""IAM / authorization platforms for OKTIMAS — rows #435–#443.

Clean-room native REST clients (no upstream code copied):

* Keycloak (#435)  — Admin REST + OIDC token (client_credentials, service account)
* Casdoor (#436)   — REST API + client_credentials token
* SuperTokens (#437) — Core API ``/hello`` + generic API calls (api-key header)
* Ory Kratos (#438)  — Admin API ``/admin/identities``, ``/schemas``, ``/health/ready``
* Ory Hydra (#439)   — Admin API ``/admin/clients``, ``/health/ready``
* Oso (#440)         — Oso Cloud ``POST /v1/authorize``
* Permit.io (#441)   — PDP/API ``/v2/facts/{proj}/{env}/permission_check``, users
* OpenFGA (#442)     — ``/stores``, ``/stores/{id}/check|write|read``
* SpiceDB (#443)     — ``/v1/permissions/check|write``, ``/v1/schema/read``

Safety
------
* Import never blocked; missing httpx => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``IAM_ENV=sandbox``). Production double-gated:
  ``IAM_ENV=production`` + ``IAM_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PUT/DELETE) require ``IAM_ALLOW_WRITE=1``.
* Secrets only from env; never logged.
"""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.iam")

_PLATFORMS = {
    "keycloak": {"url_env": "KEYCLOAK_URL", "key_env": None,
                 "repo": "https://github.com/keycloak/keycloak", "license": "Apache-2.0"},
    "casdoor": {"url_env": "CASDOOR_URL", "key_env": None,
                "repo": "https://github.com/casdoor/casdoor", "license": "Apache-2.0"},
    "supertokens": {"url_env": "SUPERTOKENS_URL", "key_env": "SUPERTOKENS_API_KEY",
                    "repo": "https://github.com/supertokens/supertokens-core", "license": "Apache-2.0"},
    "kratos": {"url_env": "KRATOS_URL", "key_env": "KRATOS_API_KEY",
               "repo": "https://github.com/ory/kratos", "license": "Apache-2.0"},
    "hydra": {"url_env": "HYDRA_URL", "key_env": "HYDRA_API_KEY",
              "repo": "https://github.com/ory/hydra", "license": "Apache-2.0"},
    "oso": {"url_env": "OSO_URL", "key_env": "OSO_API_KEY",
            "repo": "https://github.com/osohq/oso", "license": "Apache-2.0",
            "default_url": "https://api.osohq.com"},
    "permit": {"url_env": "PERMIT_URL", "key_env": "PERMIT_API_KEY",
               "repo": "https://github.com/permitio/opal", "license": "Apache-2.0",
               "default_url": "https://api.permit.io"},
    "openfga": {"url_env": "OPENFGA_URL", "key_env": "OPENFGA_API_TOKEN",
                "repo": "https://github.com/openfga/openfga", "license": "Apache-2.0",
                "default_url": "http://localhost:8080"},
    "spicedb": {"url_env": "SPICEDB_URL", "key_env": "SPICEDB_API_TOKEN",
                "repo": "https://github.com/authzed/spicedb", "license": "Apache-2.0",
                "default_url": "http://localhost:8443"},
}

_TOKENS: dict[str, dict[str, Any]] = {}


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_iam_available() -> bool:
    return _httpx() is not None


def _env_state(platform: str, require_write: bool = False) -> dict[str, Any]:
    platform = str(platform or "").strip().lower()
    spec = _PLATFORMS.get(platform)
    if not spec:
        return {"ok": False, "error": f"unknown platform {platform!r}; valid: {sorted(_PLATFORMS)}"}
    env = (os.getenv("IAM_ENV") or "sandbox").strip().lower()
    base = (os.getenv(spec["url_env"]) or spec.get("default_url") or "").strip().rstrip("/")
    key = (os.getenv(spec["key_env"]) or "").strip() if spec["key_env"] else ""
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "IAM_ENV must be 'sandbox' or 'production', got %r" % env}
    if not base:
        return {"ok": False, "env": env, "error": f"missing credentials: set {spec['url_env']}"}
    if spec["key_env"] and not key and platform in ("oso", "permit"):
        return {"ok": False, "env": env, "error": f"missing credentials: set {spec['key_env']}"}
    if platform == "keycloak" and not (os.getenv("KEYCLOAK_CLIENT_ID") and os.getenv("KEYCLOAK_CLIENT_SECRET")):
        return {"ok": False, "env": env,
                "error": "missing credentials: set KEYCLOAK_URL, KEYCLOAK_CLIENT_ID and KEYCLOAK_CLIENT_SECRET"}
    if platform == "casdoor" and not (os.getenv("CASDOOR_CLIENT_ID") and os.getenv("CASDOOR_CLIENT_SECRET")):
        return {"ok": False, "env": env,
                "error": "missing credentials: set CASDOOR_URL, CASDOOR_CLIENT_ID and CASDOOR_CLIENT_SECRET"}
    if env == "production" and os.getenv("IAM_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production IAM refused: set IAM_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("IAM_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set IAM_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "platform": platform, "base": base, "api_key": key}


def iam_config_summary() -> dict[str, Any]:
    env = (os.getenv("IAM_ENV") or "sandbox").strip().lower()
    rows = []
    for name in _PLATFORMS:
        state = _env_state(name)
        rows.append({"platform": name, "ready": bool(state.get("ok")),
                     "error": state.get("error", "")})
    return {"env": env, "platforms": rows,
            "live_gate": "IAM_ENV=production + IAM_ALLOW_LIVE=1",
            "write_gate": "IAM_ALLOW_WRITE=1"}


# --------------------------------------------------------------------------- #
# request builder (pure) + HTTP
# --------------------------------------------------------------------------- #
def iam_build_request(platform: str, method: str, path: str, *, body: Any = None,
                      params: Mapping[str, Any] | None = None, token: str = "",
                      require_write: bool = False) -> dict[str, Any]:
    state = _env_state(platform, require_write=require_write)
    if not state.get("ok"):
        return dict(state)
    name = state["platform"]
    method = str(method or "GET").upper()
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not path.startswith("/"):
        path = "/" + path
    url = state["base"] + path
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            from urllib.parse import urlencode
            url += ("&" if "?" in url else "?") + urlencode(clean)
    headers: dict[str, str] = {"Accept": "application/json"}
    auth = token or state.get("api_key") or ""
    if name == "supertokens" and state.get("api_key"):
        headers["api-key"] = state["api_key"]
    elif auth:
        headers["Authorization"] = f"Bearer {auth}"
    payload = None
    if body is not None:
        if isinstance(body, (str, bytes)):
            payload = body if isinstance(body, str) else body.decode("utf-8", "replace")
        else:
            headers["Content-Type"] = "application/json"
            payload = json.dumps(body, separators=(",", ":"))
    return {"ok": True, "platform": name, "method": method, "url": url,
            "headers": headers, "body": payload, "env": state["env"]}


def _call(platform: str, method: str, path: str, *, body: Any = None,
          params: Mapping[str, Any] | None = None, token: str = "",
          form: Mapping[str, Any] | None = None,
          require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    if form is not None:
        # Form-encoded token requests: build manually (needs form content type)
        state = _env_state(platform, require_write=require_write)
        if not state.get("ok"):
            return dict(state)
        path = str(path or "")
        if not path.startswith("/"):
            path = "/" + path
        built = {"method": str(method or "POST").upper(),
                 "url": state["base"] + path,
                 "headers": {"Accept": "application/json",
                             "Content-Type": "application/x-www-form-urlencoded"},
                 "body": "&".join(f"{k}={v}" for k, v in form.items())}
    else:
        built = iam_build_request(platform, method, path, body=body, params=params,
                                  token=token, require_write=require_write)
    if not built.get("ok"):
        return built
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(built["method"], built["url"],
                                      headers=built["headers"],
                                      content=built["body"].encode("utf-8") if built["body"] else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "platform": built.get("platform", platform),
                           "env": built.get("env", ""), "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# Keycloak
# --------------------------------------------------------------------------- #
def _kc_realm() -> str:
    return (os.getenv("KEYCLOAK_REALM") or "master").strip()


def keycloak_token(force: bool = False) -> dict[str, Any]:
    cached = _TOKENS.get("keycloak")
    if cached and not force and cached.get("expires_at", 0) > time.time() + 30:
        return {"ok": True, "access_token": cached["token"], "cached": True}
    state = _env_state("keycloak")
    if not state.get("ok"):
        return dict(state)
    out = _call("keycloak", "POST",
                f"/realms/{_kc_realm()}/protocol/openid-connect/token",
                form={"grant_type": "client_credentials",
                      "client_id": os.getenv("KEYCLOAK_CLIENT_ID", ""),
                      "client_secret": os.getenv("KEYCLOAK_CLIENT_SECRET", "")})
    if not out.get("ok"):
        return out
    token = (out.get("data") or {}).get("access_token")
    if not token:
        return {"ok": False, "error": "no access_token in Keycloak response"}
    expires = int((out.get("data") or {}).get("expires_in") or 60)
    _TOKENS["keycloak"] = {"token": token, "expires_at": time.time() + expires}
    return {"ok": True, "access_token": token, "cached": False}


def _kc_token_or_err() -> tuple[str, dict[str, Any] | None]:
    cached = _TOKENS.get("keycloak")
    if cached and cached.get("expires_at", 0) > time.time() + 30:
        return cached["token"], None
    got = keycloak_token()
    if not got.get("ok"):
        return "", got
    return got["access_token"], None


def keycloak_list_users(search: str = "", max_results: int = 50) -> dict[str, Any]:
    token, err = _kc_token_or_err()
    if err:
        return err
    params = {"max": int(max_results or 50)}
    if search:
        params["search"] = str(search)
    return _call("keycloak", "GET", f"/admin/realms/{_kc_realm()}/users",
                 params=params, token=token)


def keycloak_list_clients() -> dict[str, Any]:
    token, err = _kc_token_or_err()
    if err:
        return err
    return _call("keycloak", "GET", f"/admin/realms/{_kc_realm()}/clients", token=token)


def keycloak_list_groups() -> dict[str, Any]:
    token, err = _kc_token_or_err()
    if err:
        return err
    return _call("keycloak", "GET", f"/admin/realms/{_kc_realm()}/groups", token=token)


def keycloak_discovery() -> dict[str, Any]:
    return _call("keycloak", "GET",
                 f"/realms/{_kc_realm()}/.well-known/openid-configuration", token="x")


# --------------------------------------------------------------------------- #
# Casdoor
# --------------------------------------------------------------------------- #
def casdoor_token(force: bool = False) -> dict[str, Any]:
    cached = _TOKENS.get("casdoor")
    if cached and not force and cached.get("expires_at", 0) > time.time() + 30:
        return {"ok": True, "access_token": cached["token"], "cached": True}
    state = _env_state("casdoor")
    if not state.get("ok"):
        return dict(state)
    out = _call("casdoor", "POST", "/api/login", body={
        "grant_type": "client_credentials",
        "client_id": os.getenv("CASDOOR_CLIENT_ID", ""),
        "client_secret": os.getenv("CASDOOR_CLIENT_SECRET", ""),
    })
    if not out.get("ok"):
        return out
    payload = out.get("data") or {}
    token = payload.get("accessToken") or (payload.get("data") or {}).get("accessToken") if isinstance(payload, dict) else None
    if not token:
        return {"ok": False, "error": "no accessToken in Casdoor response"}
    _TOKENS["casdoor"] = {"token": token, "expires_at": time.time() + 3600}
    return {"ok": True, "access_token": token, "cached": False}


def _casdoor_token_or_err() -> tuple[str, dict[str, Any] | None]:
    cached = _TOKENS.get("casdoor")
    if cached and cached.get("expires_at", 0) > time.time() + 30:
        return cached["token"], None
    got = casdoor_token()
    if not got.get("ok"):
        return "", got
    return got["access_token"], None


def casdoor_get_users(owner: str = "") -> dict[str, Any]:
    token, err = _casdoor_token_or_err()
    if err:
        return err
    params = {"owner": owner or os.getenv("CASDOOR_ORGANIZATION", "")}
    if params["owner"]:
        return _call("casdoor", "GET", "/api/get-users", params=params, token=token)
    return _call("casdoor", "GET", "/api/get-users", token=token)


def casdoor_get_organizations() -> dict[str, Any]:
    token, err = _casdoor_token_or_err()
    if err:
        return err
    return _call("casdoor", "GET", "/api/get-organizations", token=token)


def casdoor_get_applications() -> dict[str, Any]:
    token, err = _casdoor_token_or_err()
    if err:
        return err
    return _call("casdoor", "GET", "/api/get-applications", token=token)


# --------------------------------------------------------------------------- #
# SuperTokens
# --------------------------------------------------------------------------- #
def supertokens_hello() -> dict[str, Any]:
    return _call("supertokens", "GET", "/hello")


def supertokens_api(method: str, path: str, body: Any = None) -> dict[str, Any]:
    return _call("supertokens", method, path, body=body,
                 require_write=str(method).upper() in ("POST", "PUT", "DELETE"))


# --------------------------------------------------------------------------- #
# Ory Kratos / Hydra
# --------------------------------------------------------------------------- #
def kratos_ready() -> dict[str, Any]:
    return _call("kratos", "GET", "/health/ready")


def kratos_list_identities(page_size: int = 50) -> dict[str, Any]:
    return _call("kratos", "GET", "/admin/identities",
                 params={"page_size": int(page_size or 50)})


def kratos_list_schemas() -> dict[str, Any]:
    return _call("kratos", "GET", "/schemas")


def hydra_ready() -> dict[str, Any]:
    return _call("hydra", "GET", "/health/ready")


def hydra_list_clients(limit: int = 50) -> dict[str, Any]:
    return _call("hydra", "GET", "/admin/clients", params={"limit": int(limit or 50)})


def hydra_get_client(client_id: str) -> dict[str, Any]:
    client_id = str(client_id or "").strip()
    if not client_id:
        return {"ok": False, "error": "client_id is required"}
    return _call("hydra", "GET", f"/admin/clients/{client_id}")


# --------------------------------------------------------------------------- #
# Oso
# --------------------------------------------------------------------------- #
def oso_authorize(actor: str, action: str, resource: str,
                  context: Mapping[str, Any] | None = None) -> dict[str, Any]:
    if not actor or not action or not resource:
        return {"ok": False, "error": "actor, action and resource are required"}
    body: dict[str, Any] = {"actor": str(actor), "action": str(action),
                            "resource": str(resource)}
    if context:
        body["context"] = dict(context)
    return _call("oso", "POST", "/v1/authorize", body=body)


# --------------------------------------------------------------------------- #
# Permit.io
# --------------------------------------------------------------------------- #
def permit_permission_check(user: str, action: str, resource: str,
                            project: str = "", environment: str = "") -> dict[str, Any]:
    if not user or not action or not resource:
        return {"ok": False, "error": "user, action and resource are required"}
    project = (project or os.getenv("PERMIT_PROJECT") or "").strip()
    environment = (environment or os.getenv("PERMIT_ENV") or "env").strip()
    if not project:
        return {"ok": False, "error": "project is required (arg or PERMIT_PROJECT)"}
    return _call("permit", "POST",
                 f"/v2/facts/{project}/{environment}/permission_check",
                 body={"user": str(user), "action": str(action), "resource": str(resource)})


def permit_list_users(project: str = "", environment: str = "") -> dict[str, Any]:
    project = (project or os.getenv("PERMIT_PROJECT") or "").strip()
    environment = (environment or os.getenv("PERMIT_ENV") or "env").strip()
    if not project:
        return {"ok": False, "error": "project is required (arg or PERMIT_PROJECT)"}
    return _call("permit", "GET", f"/v2/facts/{project}/{environment}/users")


# --------------------------------------------------------------------------- #
# OpenFGA
# --------------------------------------------------------------------------- #
def openfga_list_stores() -> dict[str, Any]:
    return _call("openfga", "GET", "/stores")


def openfga_create_store(name: str) -> dict[str, Any]:
    name = str(name or "").strip()
    if not name:
        return {"ok": False, "error": "name is required"}
    return _call("openfga", "POST", "/stores", body={"name": name}, require_write=True)


def _fga_store(store_id: str = "") -> str:
    return (store_id or os.getenv("OPENFGA_STORE_ID") or "").strip()


def openfga_check(user: str, relation: str, obj: str, store_id: str = "") -> dict[str, Any]:
    if not user or not relation or not obj:
        return {"ok": False, "error": "user, relation and object are required"}
    store = _fga_store(store_id)
    if not store:
        return {"ok": False, "error": "store_id is required (arg or OPENFGA_STORE_ID)"}
    return _call("openfga", "POST", f"/stores/{store}/check",
                 body={"tuple_key": {"user": user, "relation": relation, "object": obj}})


def openfga_write(writes: list | None = None, deletes: list | None = None,
                  store_id: str = "") -> dict[str, Any]:
    store = _fga_store(store_id)
    if not store:
        return {"ok": False, "error": "store_id is required (arg or OPENFGA_STORE_ID)"}
    if not writes and not deletes:
        return {"ok": False, "error": "writes or deletes are required"}
    body: dict[str, Any] = {}
    if writes:
        body["writes"] = {"tuple_keys": list(writes)}
    if deletes:
        body["deletes"] = {"tuple_keys": list(deletes)}
    return _call("openfga", "POST", f"/stores/{store}/write", body=body, require_write=True)


def openfga_read(user: str = "", relation: str = "", obj: str = "",
                 store_id: str = "") -> dict[str, Any]:
    store = _fga_store(store_id)
    if not store:
        return {"ok": False, "error": "store_id is required (arg or OPENFGA_STORE_ID)"}
    tuple_key: dict[str, Any] = {}
    if user:
        tuple_key["user"] = user
    if relation:
        tuple_key["relation"] = relation
    if obj:
        tuple_key["object"] = obj
    return _call("openfga", "POST", f"/stores/{store}/read", body={"tuple_key": tuple_key})


# --------------------------------------------------------------------------- #
# SpiceDB
# --------------------------------------------------------------------------- #
def spicedb_check(resource_type: str, resource_id: str, permission: str,
                  subject_type: str, subject_id: str,
                  subject_relation: str = "") -> dict[str, Any]:
    for value, label in ((resource_type, "resource_type"), (resource_id, "resource_id"),
                         (permission, "permission"), (subject_type, "subject_type"),
                         (subject_id, "subject_id")):
        if not str(value or "").strip():
            return {"ok": False, "error": f"{label} is required"}
    subject: dict[str, Any] = {"object": {"object_type": subject_type, "object_id": subject_id}}
    if subject_relation:
        subject["optional_relation"] = subject_relation
    body = {"resource": {"object_type": resource_type, "object_id": resource_id},
            "permission": permission, "subject": subject}
    return _call("spicedb", "POST", "/v1/permissions/check", body=body)


def spicedb_write(writes: list | None = None, deletions: list | None = None) -> dict[str, Any]:
    if not writes and not deletions:
        return {"ok": False, "error": "writes or deletions are required"}
    body: dict[str, Any] = {}
    if writes:
        body["updates"] = body.get("updates", {})
        body["updates"]["operation"] = "OPERATION_TOUCH"
        body["updates"]["relationships"] = list(writes)
    if deletions:
        body.setdefault("updates", {})["operation"] = "OPERATION_DELETE"
        body["updates"]["relationships"] = list(deletions)
    return _call("spicedb", "POST", "/v1/permissions/write", body=body, require_write=True)


def spicedb_read_schema() -> dict[str, Any]:
    return _call("spicedb", "GET", "/v1/schema/read")


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def iam_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS IAM / authorization platforms",
        "platforms": {name: {"repo": spec["repo"], "license": spec["license"]}
                      for name, spec in _PLATFORMS.items()},
        "license": "clean-room clients (no upstream code copied)",
        "available": is_iam_available(),
        "default_env": "sandbox",
        "live_gate": "IAM_ENV=production + IAM_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "IAM_ALLOW_WRITE=1",
        "capabilities": [
            "is_iam_available", "iam_config_summary", "iam_build_request",
            "keycloak_token", "keycloak_list_users", "keycloak_list_clients",
            "keycloak_list_groups", "keycloak_discovery",
            "casdoor_token", "casdoor_get_users", "casdoor_get_organizations",
            "casdoor_get_applications",
            "supertokens_hello", "supertokens_api",
            "kratos_ready", "kratos_list_identities", "kratos_list_schemas",
            "hydra_ready", "hydra_list_clients", "hydra_get_client",
            "oso_authorize", "permit_permission_check", "permit_list_users",
            "openfga_list_stores", "openfga_create_store", "openfga_check",
            "openfga_write", "openfga_read",
            "spicedb_check", "spicedb_write", "spicedb_read_schema",
        ],
    }


__all__ = [name for name in dir() if not name.startswith("_") and name not in (
    "annotations", "json", "logging", "os", "time", "Any", "Mapping", "logger")]
