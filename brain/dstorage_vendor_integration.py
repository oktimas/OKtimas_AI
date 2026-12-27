"""Decentralized storage + remaining vendor APIs for OKTIMAS.

Rows: #649–#652 (DocuWare/M-Files/SharePoint), #662–#681 (Resilio/Internxt/Proton/MEGA,
Sia/Storj/Filecoin/Swarm/4everland/Bundlr/Ceramic/IDX/Lens/Farcaster/Nostr),
#735–#736 (Kustomer/Gladly), #588/#590/#591 (Vikunja/Focalboard/osTicket),
#740/#741/#750/#754/#755/#758/#759/#760 (Nextiva/8x8/GoAutoDial/OpenSIPS/Yate/Five9/NICE/Calabrio).

Clean-room native REST/JSON-RPC builders (+ boto3 Storj S3-compatible). No upstream
code copied. Commands/notes for services jinka koi public REST API nahi.

Safety
------
* Import never blocked; missing httpx/boto3 => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``DSTORAGE_ENV=sandbox``). Production double-gated:
  ``DSTORAGE_ENV=production`` + ``DSTORAGE_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PUT/DELETE) require ``DSTORAGE_ALLOW_WRITE=1``.
* Secrets only from env; never logged.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.dstorage")

_ENV_KEYS = ("DSTORAGE_ENV", "DSTORAGE_ALLOW_LIVE", "DSTORAGE_ALLOW_WRITE",
             "SIA_URL", "SIA_PASSWORD", "STORJ_ENDPOINT", "STORJ_ACCESS_KEY",
             "STORJ_SECRET_KEY", "FILECOIN_RPC_URL", "SWARM_URL",
             "FOREVERLAND_URL", "BUNDLR_URL", "CERAMIC_URL", "IDX_URL",
             "LENS_API_URL", "FARCASTER_API_URL", "NOSTR_RELAY",
             "DOCUWARE_HOST", "DOCUWARE_TOKEN", "MFILES_HOST", "MFILES_API_KEY",
             "MFILES_VAULT_GUID", "SHAREPOINT_ACCESS_TOKEN",
             "RESILIO_URL", "RESILIO_TOKEN", "INTERNXT_TOKEN",
             "KUSTOMER_API_TOKEN", "GLADLY_EMAIL", "GLADLY_API_TOKEN",
             "VIKUNJA_URL", "VIKUNJA_API_TOKEN", "FOCALBOARD_URL", "FOCALBOARD_TOKEN",
             "OSTICKET_URL", "OSTICKET_API_KEY",
             "NEXTIVA_URL", "NEXTIVA_TOKEN", "EIGHTBYEIGHT_URL", "EIGHTBYEIGHT_TOKEN",
             "GOAUTODIAL_URL", "GOAUTODIAL_USER", "GOAUTODIAL_PASSWORD",
             "OPENSIPS_MI_URL", "OPENSIPS_MI_PASSWORD", "YATE_URL",
             "FIVE9_URL", "FIVE9_USERNAME", "FIVE9_PASSWORD",
             "NICE_API_URL", "NICE_ACCESS_TOKEN", "CALABRIO_URL", "CALABRIO_TOKEN")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_dstorage_vendor_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("DSTORAGE_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "DSTORAGE_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("DSTORAGE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production storage/vendor refused: set DSTORAGE_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("DSTORAGE_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set DSTORAGE_ALLOW_WRITE=1"}
    return {"ok": True, "env": env}


def dstorage_config_summary() -> dict[str, Any]:
    env = (os.getenv("DSTORAGE_ENV") or "sandbox").strip().lower()
    keys = ["SIA_URL", "STORJ_ENDPOINT", "FILECOIN_RPC_URL", "SWARM_URL",
            "BUNDLR_URL", "CERAMIC_URL", "LENS_API_URL", "DOCUWARE_HOST",
            "MFILES_HOST", "SHAREPOINT_ACCESS_TOKEN", "RESILIO_URL",
            "KUSTOMER_API_TOKEN", "VIKUNJA_API_TOKEN", "FOCALBOARD_TOKEN",
            "OSTICKET_API_KEY"]
    return {"env": env,
            "configured": {k: bool(os.getenv(k)) for k in keys},
            "live_gate": "DSTORAGE_ENV=production + DSTORAGE_ALLOW_LIVE=1 (Tier 3)",
            "write_gate": "DSTORAGE_ALLOW_WRITE=1"}


def _http(method: str, url: str, *, headers: Mapping[str, str] | None = None,
          auth: tuple[str, str] | None = None, params: Mapping[str, Any] | None = None,
          json_body: Any = None, require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    gate = _gate(require_write=require_write)
    if not gate.get("ok"):
        return gate
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.request(method, url, headers=dict(headers or {}),
                                      params=dict(params or {}) if params else None,
                                      auth=auth, json=json_body)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "env": gate["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# generic builder
# --------------------------------------------------------------------------- #
def dstorage_build_request(service: str, path: str = "", *,
                           params: Mapping[str, Any] | None = None,
                           method: str = "GET", body: Any = None,
                           require_write: bool = False) -> dict[str, Any]:
    gate = _gate(require_write=require_write or str(method).upper() in ("POST", "PUT", "DELETE"))
    if not gate.get("ok"):
        return gate
    name = str(service or "").strip().lower()
    method = str(method or "GET").upper()
    headers: dict[str, str] = {"Accept": "application/json"}
    auth: tuple[str, str] | None = None
    base = ""
    payload = body

    def _need(*envs: str) -> str | None:
        missing = [e for e in envs if not (os.getenv(e) or "").strip()]
        return ("missing credentials: set " + ", ".join(missing)) if missing else None

    if name == "sia":
        url = (os.getenv("SIA_URL") or "").strip().rstrip("/")
        err = _need("SIA_URL", "SIA_PASSWORD")
        if err:
            return {"ok": False, "error": err}
        base = url + "/api"
        auth = ("", os.getenv("SIA_PASSWORD", ""))
        p = str(path or "").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
    elif name == "filecoin":
        base = (os.getenv("FILECOIN_RPC_URL") or "https://api.node.glif.io/rpc/v1").strip()
        method = "POST"
        headers["Content-Type"] = "application/json"
        payload = {"jsonrpc": "2.0", "id": 1, "method": str(path or "Filecoin.ChainHead"),
                   "params": list(body.get("params", []) if isinstance(body, Mapping) else [])}
        built_url = base
    elif name == "swarm":
        base = (os.getenv("SWARM_URL") or "http://localhost:1633").strip().rstrip("/")
        p = str(path or "/health").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
    elif name == "bundlr":
        base = (os.getenv("BUNDLR_URL") or "https://node2.bundlr.network").strip().rstrip("/")
        p = str(path or "/info").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
    elif name == "ceramic":
        base = (os.getenv("CERAMIC_URL") or "").strip().rstrip("/")
        if not base:
            return {"ok": False, "error": "missing credentials: set CERAMIC_URL"}
        p = str(path or "").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
    elif name == "lens":
        base = (os.getenv("LENS_API_URL") or "https://api.lens.dev").strip().rstrip("/")
        method = "POST"
        headers["Content-Type"] = "application/json"
        payload = body if body is not None else {"query": str(path or "")}
        built_url = base
    elif name == "farcaster":
        base = (os.getenv("FARCASTER_API_URL") or "https://hub-api.neynar.com").strip().rstrip("/")
        p = str(path or "/v1/info").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        key = (os.getenv("NEYNAR_API_KEY") or "").strip()
        if key:
            headers["x-api-key"] = key
    elif name == "nostr":
        # NIP-05 resolution: path = "domain/name"
        raw = str(path or "").strip().strip("/")
        domain, _, nm = raw.partition("/")
        if not domain:
            return {"ok": False, "error": "path must be '<domain>/<name>'"}
        built_url = f"https://{domain}/.well-known/nostr.json?" + urlencode({"name": nm})
    elif name == "docuware":
        host = (os.getenv("DOCUWARE_HOST") or "").strip().rstrip("/")
        token = (os.getenv("DOCUWARE_TOKEN") or "").strip()
        if not host or not token:
            return {"ok": False, "error": "missing credentials: set DOCUWARE_HOST and DOCUWARE_TOKEN"}
        p = str(path or "/DocuWare/Platform/").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = host + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "mfiles":
        host = (os.getenv("MFILES_HOST") or "").strip().rstrip("/")
        key = (os.getenv("MFILES_API_KEY") or "").strip()
        if not host or not key:
            return {"ok": False, "error": "missing credentials: set MFILES_HOST and MFILES_API_KEY"}
        p = str(path or "/REST/").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = host + p
        headers["X-Api-Key"] = key
        vault = (os.getenv("MFILES_VAULT_GUID") or "").strip()
        if vault:
            headers["X-Extensions-Vault-GUID"] = vault
    elif name == "sharepoint":
        token = (os.getenv("SHAREPOINT_ACCESS_TOKEN") or "").strip()
        if not token:
            return {"ok": False, "error": "missing credentials: set SHAREPOINT_ACCESS_TOKEN"}
        base = "https://graph.microsoft.com/v1.0"
        p = str(path or "/sites").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "resilio":
        base = (os.getenv("RESILIO_URL") or "").strip().rstrip("/")
        token = (os.getenv("RESILIO_TOKEN") or "").strip()
        if not base or not token:
            return {"ok": False, "error": "missing credentials: set RESILIO_URL and RESILIO_TOKEN"}
        p = str(path or "/api/v1/").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        params = dict(params or {})
        params["token"] = token
    elif name == "kustomer":
        token = (os.getenv("KUSTOMER_API_TOKEN") or "").strip()
        if not token:
            return {"ok": False, "error": "missing credentials: set KUSTOMER_API_TOKEN"}
        base = "https://api.kustomerapp.com/v1"
        p = str(path or "/customers").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "gladly":
        email = (os.getenv("GLADLY_EMAIL") or "").strip()
        token = (os.getenv("GLADLY_API_TOKEN") or "").strip()
        if not email or not token:
            return {"ok": False, "error": "missing credentials: set GLADLY_EMAIL and GLADLY_API_TOKEN"}
        base = "https://api.gladly.com/rest"
        p = str(path or "/customers").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        auth = (email, token)
    elif name == "vikunja":
        base = (os.getenv("VIKUNJA_URL") or "").strip().rstrip("/")
        token = (os.getenv("VIKUNJA_API_TOKEN") or "").strip()
        if not base or not token:
            return {"ok": False, "error": "missing credentials: set VIKUNJA_URL and VIKUNJA_API_TOKEN"}
        p = str(path or "/api/v1/projects").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "focalboard":
        base = (os.getenv("FOCALBOARD_URL") or "").strip().rstrip("/")
        token = (os.getenv("FOCALBOARD_TOKEN") or "").strip()
        if not base or not token:
            return {"ok": False, "error": "missing credentials: set FOCALBOARD_URL and FOCALBOARD_TOKEN"}
        p = str(path or "/api/v2/teams/0/boards").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "osticket":
        base = (os.getenv("OSTICKET_URL") or "").strip().rstrip("/")
        key = (os.getenv("OSTICKET_API_KEY") or "").strip()
        if not base or not key:
            return {"ok": False, "error": "missing credentials: set OSTICKET_URL and OSTICKET_API_KEY"}
        p = str(path or "/api/http.php/tickets.json").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["X-API-Key"] = key
    elif name == "goautodial":
        base = (os.getenv("GOAUTODIAL_URL") or "").strip().rstrip("/")
        user = (os.getenv("GOAUTODIAL_USER") or "").strip()
        password = os.getenv("GOAUTODIAL_PASSWORD") or ""
        if not base or not user or not password:
            return {"ok": False, "error": "missing credentials: set GOAUTODIAL_URL, GOAUTODIAL_USER and GOAUTODIAL_PASSWORD"}
        built_url = base + "/vicidial/non_agent_api.php"
        params = dict(params or {})
        params.update({"user": user, "pass": password, "source": "oktimas",
                       "function": str(path or "agent_status")})
    elif name == "opensips":
        base = (os.getenv("OPENSIPS_MI_URL") or "").strip().rstrip("/")
        password = os.getenv("OPENSIPS_MI_PASSWORD") or ""
        if not base:
            return {"ok": False, "error": "missing credentials: set OPENSIPS_MI_URL"}
        method = "POST"
        headers["Content-Type"] = "application/json"
        payload = {"jsonrpc": "2.0", "id": 1, "method": str(path or "mi_list"),
                   "params": list(body.get("params", []) if isinstance(body, Mapping) else [])}
        built_url = base
        if password:
            params = dict(params or {})
            params["password"] = password
    elif name == "nice":
        token = (os.getenv("NICE_ACCESS_TOKEN") or "").strip()
        base = (os.getenv("NICE_API_URL") or "https://api.incontact.com/InContactAPI/services/v28.0").strip().rstrip("/")
        if not token:
            return {"ok": False, "error": "missing credentials: set NICE_ACCESS_TOKEN"}
        p = str(path or "/agents").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "five9":
        base = (os.getenv("FIVE9_URL") or "https://api.five9.com/wsadmin/v2").strip().rstrip("/")
        p = str(path or "").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        err = _need("FIVE9_USERNAME", "FIVE9_PASSWORD")
        if err:
            return {"ok": False, "error": err}
        auth = (os.getenv("FIVE9_USERNAME", ""), os.getenv("FIVE9_PASSWORD", ""))
        headers["Accept"] = "text/xml"
    elif name == "nextiva":
        base = (os.getenv("NEXTIVA_URL") or "").strip().rstrip("/")
        token = (os.getenv("NEXTIVA_TOKEN") or "").strip()
        if not base or not token:
            return {"ok": False, "error": "missing credentials: set NEXTIVA_URL and NEXTIVA_TOKEN"}
        p = str(path or "/").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "eightbyeight":
        base = (os.getenv("EIGHTBYEIGHT_URL") or "").strip().rstrip("/")
        token = (os.getenv("EIGHTBYEIGHT_TOKEN") or "").strip()
        if not base or not token:
            return {"ok": False, "error": "missing credentials: set EIGHTBYEIGHT_URL and EIGHTBYEIGHT_TOKEN"}
        p = str(path or "/").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "calabrio":
        base = (os.getenv("CALABRIO_URL") or "").strip().rstrip("/")
        token = (os.getenv("CALABRIO_TOKEN") or "").strip()
        if not base or not token:
            return {"ok": False, "error": "missing credentials: set CALABRIO_URL and CALABRIO_TOKEN"}
        p = str(path or "/").strip()
        if p and not p.startswith("/"):
            p = "/" + p
        built_url = base + p
        headers["Authorization"] = f"Bearer {token}"
    elif name == "yate":
        base = (os.getenv("YATE_URL") or "").strip().rstrip("/")
        if not base:
            return {"ok": False, "error": "missing credentials: set YATE_URL"}
        built_url = base + "/" + str(path or "").lstrip("/")
        headers["Accept"] = "application/json"
    else:
        return {"ok": False, "error": f"unknown service {service!r}"}

    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        built_url += ("&" if "?" in built_url else "?") + urlencode(clean)
    if body is not None and payload is body and name not in ("filecoin", "lens", "opensips"):
        headers["Content-Type"] = "application/json"
    return {"ok": True, "service": name, "method": method, "url": built_url,
            "headers": headers, "auth": auth, "body": payload, "env": gate["env"]}


def _call(service: str, path: str = "", *, params: Mapping[str, Any] | None = None,
          method: str = "GET", body: Any = None, require_write: bool = False) -> dict[str, Any]:
    built = dstorage_build_request(service, path, params=params, method=method, body=body,
                                   require_write=require_write)
    if not built.get("ok"):
        return built
    return _http(built["method"], built["url"], headers=built["headers"],
                 auth=built["auth"], json_body=built["body"], require_write=require_write)


# --------------------------------------------------------------------------- #
# convenience helpers
# --------------------------------------------------------------------------- #
def sia_state() -> dict[str, Any]:
    return _call("sia", "/bus/state")


def swarm_health() -> dict[str, Any]:
    return _call("swarm", "/health")


def filecoin_chain_head() -> dict[str, Any]:
    return _call("filecoin", "Filecoin.ChainHead")


def bundlr_info() -> dict[str, Any]:
    return _call("bundlr", "/info")


def nostr_resolve_nip05(domain: str, name: str = "") -> dict[str, Any]:
    domain = str(domain or "").strip()
    if not domain:
        return {"ok": False, "error": "domain is required"}
    return _call("nostr", f"{domain}/{name}")


def sharepoint_list_sites() -> dict[str, Any]:
    return _call("sharepoint", "/sites")


def sharepoint_list_drives() -> dict[str, Any]:
    return _call("sharepoint", "/drives")


def vikunja_list_projects() -> dict[str, Any]:
    return _call("vikunja", "/api/v1/projects")


def focalboard_list_boards() -> dict[str, Any]:
    return _call("focalboard", "/api/v2/teams/0/boards")


def kustomer_list_customers(limit: int = 20) -> dict[str, Any]:
    return _call("kustomer", "/customers", params={"page": 1, "per_page": int(limit or 20)})


def gladly_list_customers(limit: int = 20) -> dict[str, Any]:
    return _call("gladly", "/customers", params={"limit": int(limit or 20)})


def storj_list_buckets() -> dict[str, Any]:
    """Storj DCS via S3-compatible gateway (boto3)."""
    gate = _gate()
    if not gate.get("ok"):
        return gate
    missing = [e for e in ("STORJ_ENDPOINT", "STORJ_ACCESS_KEY", "STORJ_SECRET_KEY")
               if not (os.getenv(e) or "").strip()]
    if missing:
        return {"ok": False, "error": "missing credentials: set " + ", ".join(missing)}
    try:
        import boto3  # type: ignore

        client = boto3.client("s3",
                              endpoint_url=os.getenv("STORJ_ENDPOINT", "").strip(),
                              aws_access_key_id=os.getenv("STORJ_ACCESS_KEY", "").strip(),
                              aws_secret_access_key=os.getenv("STORJ_SECRET_KEY", "").strip())
        buckets = [b.get("Name", "") for b in client.list_buckets().get("Buckets", [])]
        return {"ok": True, "env": gate["env"], "buckets": buckets}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def dstorage_vendor_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS decentralized storage + remaining vendor APIs",
        "services": ["sia", "storj", "filecoin", "swarm", "bundlr", "ceramic", "lens",
                     "farcaster", "nostr", "docuware", "mfiles", "sharepoint",
                     "resilio", "kustomer", "gladly", "vikunja", "focalboard",
                     "osticket", "goautodial", "opensips", "nice", "five9",
                     "nextiva", "eightbyeight", "calabrio", "yate"],
        "notes": {
            "proton_drive": "no public API (not covered)",
            "mega": "no official Python REST API (not covered)",
            "internxt": "private API — not covered",
            "4everland": "gateway/CDN — Arweave/IPFS paths cover storage",
            "idx": "Ceramic IDX — Ceramic builder covers node",
        },
        "available": is_dstorage_vendor_available(),
        "default_env": "sandbox",
        "live_gate": "DSTORAGE_ENV=production + DSTORAGE_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "DSTORAGE_ALLOW_WRITE=1",
        "capabilities": [
            "is_dstorage_vendor_available", "dstorage_config_summary",
            "dstorage_build_request",
            "sia_state", "storj_list_buckets", "filecoin_chain_head", "swarm_health",
            "bundlr_info", "nostr_resolve_nip05",
            "sharepoint_list_sites", "sharepoint_list_drives",
            "vikunja_list_projects", "focalboard_list_boards",
            "kustomer_list_customers", "gladly_list_customers",
        ],
    }


__all__ = [
    "is_dstorage_vendor_available", "dstorage_config_summary", "dstorage_vendor_get_info",
    "dstorage_build_request", "sia_state", "storj_list_buckets", "filecoin_chain_head",
    "swarm_health", "bundlr_info", "nostr_resolve_nip05",
    "sharepoint_list_sites", "sharepoint_list_drives",
    "vikunja_list_projects", "focalboard_list_boards",
    "kustomer_list_customers", "gladly_list_customers",
]
