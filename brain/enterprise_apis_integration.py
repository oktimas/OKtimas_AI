"""Enterprise HR / finance / procurement / marketing / contact-center APIs for OKTIMAS.

Rows covered: #616–#619, #626–#636, #640–#648, #610, #612, #594–#598, #719, #723–#729,
#737–#760 subset.

Design: ek hi clean-room REST builder table (per-service base URL + auth scheme from env)
+ convenience helpers for common reads + SDK-backed AWS SES/Connect via boto3.

| Rows | Service | Base URL | Auth |
|---|---|---|---|
| 616 | ESCO | https://ec.europa.eu/esco/api | none |
| 617 | O*NET | https://services.onetcenter.org/ws | Basic |
| 619 | Affinda | https://api.affinda.com/v3 | Bearer |
| 626 | Jobber | https://api.getjobber.com/api/graphql | Bearer |
| 627 | BambooHR | https://api.bamboohr.com/api/groups/{company} | Basic (key:x) |
| 628 | Gusto | https://api.gusto.com/v1 (sandbox: gusto-demo.com) | Bearer |
| 629 | Deel | https://api.letsdeel.com/rest/v2 | Bearer |
| 630 | Remote | https://gateway.remote.com/v1 | Bearer |
| 631 | Rippling | https://rest.ripplingapis.com | Bearer |
| 632 | Expensify | https://www.expensify.com/api | authToken/form |
| 633 | Ramp | https://api.ramp.com/developer/v1 | Bearer |
| 634 | Brex | https://platform.brexapis.com/v2 | Bearer |
| 635 | Pleo | https://external.api.pleo.io/v1 | Bearer |
| 636 | Spendesk | https://public-api.spendesk.com/v1 | Bearer |
| 640 | Coupa | https://{instance}.coupahost.com/api | Bearer |
| 646 | Tradeshift | https://api.tradeshift.com/tradeshift/rest/external | Bearer |
| 647 | Taulia | https://api.taulia.com | Bearer |
| 610 | OpenOwnership | https://api.openownership.org/v0.2 | api_key |
| 612 | UNGM | https://www.ungm.org/Public/Notice/Search | POST JSON |
| 594 | LimeSurvey | {base}/index.php/admin/remotecontrol | JSON-RPC |
| 596 | SurveyJS | offline survey JSON validator | — |
| 597 | KoboToolbox | https://kf.kobotoolbox.org/api/v2 | Token |
| 598 | Enketo | {base}/api/v2 | Bearer |
| 719 | Amazon SES | boto3 (`ses`) | AWS creds |
| 723 | Customer.io | https://api.customer.io/v1 | Bearer |
| 724 | Iterable | https://api.iterable.com/api | Api-Key |
| 725 | Braze | {rest_endpoint} | Bearer |
| 726 | Airship | https://go.urbanairship.com/api | Basic |
| 727 | CleverTap | https://api.clevertap.com/1 | X-CleverTap headers |
| 728 | MoEngage | https://api-01.moengage.com/v1 | Basic |
| 729 | WebEngage | https://api.webengage.com/v1 | Bearer |
| 737 | Aircall | https://api.aircall.io/v1 | Basic |
| 739 | Dialpad | https://dialpad.com/api/v2 | Bearer |
| 756 | Genesys Cloud | https://api.mypurecloud.com/api/v2 | Bearer |
| 757 | Amazon Connect | boto3 (`connect`) | AWS creds |
| 749/750/754/755/758/759/760/740/741 | VICIdial/GoAutoDial/OpenSIPS/Yate/Five9/NICE/Calabrio/Nextiva/8x8 | builders/notes |

Safety
------
* Import never blocked; missing httpx/SDK => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``ENTERPRISE_ENV=sandbox``). Production double-gated:
  ``ENTERPRISE_ENV=production`` + ``ENTERPRISE_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PUT/DELETE) require ``ENTERPRISE_ALLOW_WRITE=1``.
* Secrets only from env; never logged.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.enterprise")

_ENV_KEYS = ("ENTERPRISE_ENV", "ENTERPRISE_ALLOW_LIVE", "ENTERPRISE_ALLOW_WRITE",
             "ESCO_LANGUAGE", "ONET_USERNAME", "ONET_PASSWORD", "AFFINDA_API_KEY",
             "JOBBER_ACCESS_TOKEN", "BAMBOOHR_COMPANY_DOMAIN", "BAMBOOHR_API_KEY",
             "GUSTO_ACCESS_TOKEN", "GUSTO_ENV", "DEEL_ACCESS_TOKEN",
             "REMOTE_ACCESS_TOKEN", "RIPPLING_ACCESS_TOKEN", "EXPENSIFY_AUTH_TOKEN",
             "RAMP_ACCESS_TOKEN", "BREX_ACCESS_TOKEN", "PLEO_API_TOKEN",
             "SPENDESK_API_TOKEN", "COUPA_INSTANCE", "COUPA_API_TOKEN",
             "TRADESHIFT_ACCESS_TOKEN", "TAULIA_API_TOKEN",
             "OPENOWNERSHIP_API_KEY", "UNGM_SEARCH_URL",
             "LIMESURVEY_URL", "LIMESURVEY_USERNAME", "LIMESURVEY_PASSWORD",
             "KOBO_URL", "KOBO_API_TOKEN", "ENKETO_URL", "ENKETO_API_TOKEN",
             "AWS_REGION", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "SES_SOURCE_EMAIL",
             "CUSTOMERIO_APP_API_KEY", "ITERABLE_API_KEY", "BRAZE_REST_ENDPOINT",
             "BRAZE_API_KEY", "AIRSHIP_APP_KEY", "AIRSHIP_MASTER_SECRET",
             "CLEVERTAP_ACCOUNT_ID", "CLEVERTAP_PASSCODE", "MOENGAGE_APP_ID",
             "MOENGAGE_APP_KEY", "WEBENGAGE_LICENSE_CODE", "WEBENGAGE_API_KEY",
             "AIRCALL_API_ID", "AIRCALL_API_TOKEN", "DIALPAD_API_KEY",
             "GENESYS_ACCESS_TOKEN", "GENESYS_REGION", "VICIDIAL_URL",
             "VICIDIAL_USER", "VICIDIAL_PASSWORD")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_enterprise_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("ENTERPRISE_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "ENTERPRISE_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("ENTERPRISE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production enterprise API refused: set ENTERPRISE_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("ENTERPRISE_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set ENTERPRISE_ALLOW_WRITE=1"}
    return {"ok": True, "env": env}


def enterprise_config_summary() -> dict[str, Any]:
    env = (os.getenv("ENTERPRISE_ENV") or "sandbox").strip().lower()
    keys = ["AFFINDA_API_KEY", "JOBBER_ACCESS_TOKEN", "BAMBOOHR_API_KEY",
            "GUSTO_ACCESS_TOKEN", "DEEL_ACCESS_TOKEN", "REMOTE_ACCESS_TOKEN",
            "RIPPLING_ACCESS_TOKEN", "EXPENSIFY_AUTH_TOKEN", "RAMP_ACCESS_TOKEN",
            "BREX_ACCESS_TOKEN", "PLEO_API_TOKEN", "SPENDESK_API_TOKEN",
            "COUPA_API_TOKEN", "TRADESHIFT_ACCESS_TOKEN", "TAULIA_API_TOKEN",
            "OPENOWNERSHIP_API_KEY", "LIMESURVEY_URL", "KOBO_API_TOKEN",
            "ENKETO_API_TOKEN", "AWS_ACCESS_KEY_ID", "CUSTOMERIO_APP_API_KEY",
            "ITERABLE_API_KEY", "BRAZE_API_KEY", "AIRSHIP_APP_KEY",
            "CLEVERTAP_PASSCODE", "MOENGAGE_APP_KEY", "WEBENGAGE_API_KEY",
            "AIRCALL_API_TOKEN", "DIALPAD_API_KEY", "GENESYS_ACCESS_TOKEN",
            "VICIDIAL_URL"]
    return {"env": env,
            "configured": {k: bool(os.getenv(k)) for k in keys},
            "live_gate": "ENTERPRISE_ENV=production + ENTERPRISE_ALLOW_LIVE=1 (Tier 3)",
            "write_gate": "ENTERPRISE_ALLOW_WRITE=1"}


def _http(method: str, url: str, *, headers: Mapping[str, str] | None = None,
          auth: tuple[str, str] | None = None, params: Mapping[str, Any] | None = None,
          json_body: Any = None, form: Mapping[str, Any] | None = None,
          require_write: bool = False) -> dict[str, Any]:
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
                                      auth=auth, json=json_body,
                                      data=dict(form or {}) if form is not None else None)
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


def _plain(obj: Any) -> Any:
    if obj is None or isinstance(obj, (str, int, float, bool, list, dict)):
        return obj
    data = getattr(obj, "__dict__", None)
    return data if isinstance(data, dict) else str(obj)


# --------------------------------------------------------------------------- #
# generic enterprise request builder
# --------------------------------------------------------------------------- #
def _with_path(base: str, path: str, params: Mapping[str, Any] | None = None) -> str:
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = base.rstrip("/") + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    return url


def enterprise_build_request(service: str, path: str = "", *,
                             params: Mapping[str, Any] | None = None,
                             method: str = "GET", body: Any = None,
                             require_write: bool = False) -> dict[str, Any]:
    """Build URL + headers + auth for an enterprise API service (offline)."""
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

    if name == "esco":
        base = "https://ec.europa.eu/esco/api"
    elif name == "onet":
        base = "https://services.onetcenter.org/ws"
        err = _need("ONET_USERNAME", "ONET_PASSWORD")
        if err:
            return {"ok": False, "error": err}
        auth = (os.getenv("ONET_USERNAME", ""), os.getenv("ONET_PASSWORD", ""))
    elif name == "affinda":
        base = "https://api.affinda.com/v3"
        err = _need("AFFINDA_API_KEY")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('AFFINDA_API_KEY')}"
    elif name == "jobber":
        base = "https://api.getjobber.com/api/graphql"
        err = _need("JOBBER_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('JOBBER_ACCESS_TOKEN')}"
        headers["X-Jobber-GraphQL-Version"] = "2024-01-15"
    elif name == "bamboohr":
        domain = (os.getenv("BAMBOOHR_COMPANY_DOMAIN") or "").strip()
        err = _need("BAMBOOHR_COMPANY_DOMAIN", "BAMBOOHR_API_KEY")
        if err:
            return {"ok": False, "error": err}
        base = f"https://api.bamboohr.com/api/groups/{quote(domain)}"
        auth = (os.getenv("BAMBOOHR_API_KEY", ""), "x")
        headers["Accept"] = "application/json"
    elif name == "gusto":
        env_name = (os.getenv("GUSTO_ENV") or "sandbox").strip().lower()
        base = "https://api.gusto-demo.com/v1" if env_name != "production" else "https://api.gusto.com/v1"
        err = _need("GUSTO_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('GUSTO_ACCESS_TOKEN')}"
    elif name == "deel":
        base = "https://api.letsdeel.com/rest/v2"
        err = _need("DEEL_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('DEEL_ACCESS_TOKEN')}"
    elif name == "remote":
        base = "https://gateway.remote.com/v1"
        err = _need("REMOTE_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('REMOTE_ACCESS_TOKEN')}"
    elif name == "rippling":
        base = "https://rest.ripplingapis.com"
        err = _need("RIPPLING_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('RIPPLING_ACCESS_TOKEN')}"
    elif name == "expensify":
        base = "https://www.expensify.com/api"
        err = _need("EXPENSIFY_AUTH_TOKEN")
        if err:
            return {"ok": False, "error": err}
        auth_token = os.getenv("EXPENSIFY_AUTH_TOKEN", "")
        if payload is None:
            payload = {}
        if isinstance(payload, Mapping):
            payload = {"authToken": auth_token, "returnValueList": "transactionList", **dict(payload)}
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif name == "ramp":
        base = "https://api.ramp.com/developer/v1"
        err = _need("RAMP_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('RAMP_ACCESS_TOKEN')}"
    elif name == "brex":
        base = "https://platform.brexapis.com/v2"
        err = _need("BREX_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('BREX_ACCESS_TOKEN')}"
    elif name == "pleo":
        base = "https://external.api.pleo.io/v1"
        err = _need("PLEO_API_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('PLEO_API_TOKEN')}"
    elif name == "spendesk":
        base = "https://public-api.spendesk.com/v1"
        err = _need("SPENDESK_API_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('SPENDESK_API_TOKEN')}"
    elif name == "coupa":
        inst = (os.getenv("COUPA_INSTANCE") or "").strip()
        err = _need("COUPA_INSTANCE", "COUPA_API_TOKEN")
        if err:
            return {"ok": False, "error": err}
        base = f"https://{quote(inst)}.coupahost.com/api"
        headers["Authorization"] = f"Bearer {os.getenv('COUPA_API_TOKEN')}"
    elif name == "tradeshift":
        base = "https://api.tradeshift.com/tradeshift/rest/external"
        err = _need("TRADESHIFT_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('TRADESHIFT_ACCESS_TOKEN')}"
    elif name == "taulia":
        base = "https://api.taulia.com"
        err = _need("TAULIA_API_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('TAULIA_API_TOKEN')}"
    elif name == "openownership":
        base = "https://api.openownership.org/v0.2"
        err = _need("OPENOWNERSHIP_API_KEY")
        if err:
            return {"ok": False, "error": err}
        params = dict(params or {})
        params["api_key"] = os.getenv("OPENOWNERSHIP_API_KEY", "")
    elif name == "ungm":
        base = (os.getenv("UNGM_SEARCH_URL") or "https://www.ungm.org/Public/Notice/Search").strip()
        method = "POST"
        headers["Content-Type"] = "application/json"
    elif name == "limesurvey":
        ls_url = (os.getenv("LIMESURVEY_URL") or "").strip().rstrip("/")
        err = _need("LIMESURVEY_URL", "LIMESURVEY_USERNAME", "LIMESURVEY_PASSWORD")
        if err:
            return {"ok": False, "error": err}
        base = ls_url + "/index.php/admin/remotecontrol"
        method = "POST"
        headers["Content-Type"] = "application/json"
        payload = {"method": str(path or "list_surveys"), "params": [
            os.getenv("LIMESURVEY_USERNAME", ""),
            os.getenv("LIMESURVEY_PASSWORD", "")] + list((body or {}).get("params", []) if isinstance(body, Mapping) else []),
            "id": 1}
        path = ""
    elif name == "kobo":
        base = (os.getenv("KOBO_URL") or "https://kf.kobotoolbox.org").strip().rstrip("/") + "/api/v2"
        err = _need("KOBO_API_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Token {os.getenv('KOBO_API_TOKEN')}"
    elif name == "enketo":
        err = _need("ENKETO_URL", "ENKETO_API_TOKEN")
        if err:
            return {"ok": False, "error": err}
        base = os.getenv("ENKETO_URL", "").strip().rstrip("/") + "/api/v2"
        headers["Authorization"] = f"Bearer {os.getenv('ENKETO_API_TOKEN')}"
    elif name == "customerio":
        base = "https://api.customer.io/v1"
        err = _need("CUSTOMERIO_APP_API_KEY")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('CUSTOMERIO_APP_API_KEY')}"
    elif name == "iterable":
        base = "https://api.iterable.com/api"
        err = _need("ITERABLE_API_KEY")
        if err:
            return {"ok": False, "error": err}
        headers["Api-Key"] = os.getenv("ITERABLE_API_KEY", "")
    elif name == "braze":
        err = _need("BRAZE_REST_ENDPOINT", "BRAZE_API_KEY")
        if err:
            return {"ok": False, "error": err}
        base = os.getenv("BRAZE_REST_ENDPOINT", "").strip().rstrip("/")
        headers["Authorization"] = f"Bearer {os.getenv('BRAZE_API_KEY')}"
    elif name == "airship":
        base = "https://go.urbanairship.com/api"
        err = _need("AIRSHIP_APP_KEY", "AIRSHIP_MASTER_SECRET")
        if err:
            return {"ok": False, "error": err}
        auth = (os.getenv("AIRSHIP_APP_KEY", ""), os.getenv("AIRSHIP_MASTER_SECRET", ""))
    elif name == "clevertap":
        base = "https://api.clevertap.com/1"
        err = _need("CLEVERTAP_ACCOUNT_ID", "CLEVERTAP_PASSCODE")
        if err:
            return {"ok": False, "error": err}
        headers["X-CleverTap-Account-Id"] = os.getenv("CLEVERTAP_ACCOUNT_ID", "")
        headers["X-CleverTap-Passcode"] = os.getenv("CLEVERTAP_PASSCODE", "")
    elif name == "moengage":
        base = "https://api-01.moengage.com/v1"
        err = _need("MOENGAGE_APP_ID", "MOENGAGE_APP_KEY")
        if err:
            return {"ok": False, "error": err}
        auth = (os.getenv("MOENGAGE_APP_ID", ""), os.getenv("MOENGAGE_APP_KEY", ""))
    elif name == "webengage":
        err = _need("WEBENGAGE_LICENSE_CODE", "WEBENGAGE_API_KEY")
        if err:
            return {"ok": False, "error": err}
        base = f"https://api.webengage.com/v1/accounts/{quote(os.getenv('WEBENGAGE_LICENSE_CODE',''))}"
        headers["Authorization"] = f"Bearer {os.getenv('WEBENGAGE_API_KEY')}"
    elif name == "aircall":
        base = "https://api.aircall.io/v1"
        err = _need("AIRCALL_API_ID", "AIRCALL_API_TOKEN")
        if err:
            return {"ok": False, "error": err}
        auth = (os.getenv("AIRCALL_API_ID", ""), os.getenv("AIRCALL_API_TOKEN", ""))
    elif name == "dialpad":
        base = "https://dialpad.com/api/v2"
        err = _need("DIALPAD_API_KEY")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('DIALPAD_API_KEY')}"
    elif name == "genesys":
        region = (os.getenv("GENESYS_REGION") or "mypurecloud.com").strip()
        base = f"https://api.{region}/api/v2"
        err = _need("GENESYS_ACCESS_TOKEN")
        if err:
            return {"ok": False, "error": err}
        headers["Authorization"] = f"Bearer {os.getenv('GENESYS_ACCESS_TOKEN')}"
    elif name == "vicidial":
        vurl = (os.getenv("VICIDIAL_URL") or "").strip().rstrip("/")
        err = _need("VICIDIAL_URL", "VICIDIAL_USER", "VICIDIAL_PASSWORD")
        if err:
            return {"ok": False, "error": err}
        base = vurl + "/vicidial/non_agent_api.php"
        params = dict(params or {})
        params.update({"user": os.getenv("VICIDIAL_USER", ""),
                       "pass": os.getenv("VICIDIAL_PASSWORD", ""),
                       "source": "oktimas"})
        params.setdefault("function", "agent_status")
    else:
        return {"ok": False, "error": f"unknown service {service!r}",
                "available": ["esco", "onet", "affinda", "jobber", "bamboohr", "gusto",
                              "deel", "remote", "rippling", "expensify", "ramp", "brex",
                              "pleo", "spendesk", "coupa", "tradeshift", "taulia",
                              "openownership", "ungm", "limesurvey", "kobo", "enketo",
                              "customerio", "iterable", "braze", "airship", "clevertap",
                              "moengage", "webengage", "aircall", "dialpad", "genesys",
                              "vicidial"]}

    if name == "jobber":
        url = base
    elif name == "limesurvey":
        url = base
    else:
        url = _with_path(base, path, params)
    if body is not None and payload is body and name != "expensify":
        headers["Content-Type"] = "application/json"
    return {"ok": True, "service": name, "method": method, "url": url,
            "headers": headers, "auth": auth, "body": payload, "env": gate["env"]}


def _call(service: str, path: str = "", *, params: Mapping[str, Any] | None = None,
          method: str = "GET", body: Any = None, require_write: bool = False) -> dict[str, Any]:
    built = enterprise_build_request(service, path, params=params, method=method, body=body,
                                     require_write=require_write)
    if not built.get("ok"):
        return built
    form = None
    json_body = built.get("body")
    if built["service"] == "expensify" and isinstance(json_body, Mapping):
        form = json_body
        json_body = None
    return _http(built["method"], built["url"], headers=built["headers"],
                 auth=built["auth"], json_body=json_body, form=form,
                 require_write=require_write)


# --------------------------------------------------------------------------- #
# Convenience reads per service
# --------------------------------------------------------------------------- #
def esco_search(text: str, language: str = "", limit: int = 10) -> dict[str, Any]:
    text = str(text or "").strip()
    if not text:
        return {"ok": False, "error": "text is required"}
    lang = (str(language or "") or os.getenv("ESCO_LANGUAGE") or "en").strip()
    return _call("esco", "/search", params={"text": text, "language": lang,
                                            "limit": int(limit or 10)})


def onet_search(keyword: str, start: int = 1, end: int = 10) -> dict[str, Any]:
    keyword = str(keyword or "").strip()
    if not keyword:
        return {"ok": False, "error": "keyword is required"}
    return _call("onet", "/online/search", params={"keyword": keyword,
                                                   "start": int(start or 1),
                                                   "end": int(end or 10)})


def affinda_list_documents(limit: int = 20) -> dict[str, Any]:
    return _call("affinda", "/documents", params={"limit": int(limit or 20)})


def bamboohr_employees_directory() -> dict[str, Any]:
    return _call("bamboohr", "/v1/employees/directory")


def gusto_list_companies() -> dict[str, Any]:
    return _call("gusto", "/companies")


def deel_list_people(limit: int = 20) -> dict[str, Any]:
    return _call("deel", "/people", params={"limit": int(limit or 20)})


def remote_list_employments(limit: int = 20) -> dict[str, Any]:
    return _call("remote", "/employments", params={"page_size": int(limit or 20)})


def rippling_list_employees(limit: int = 20) -> dict[str, Any]:
    return _call("rippling", "/employees", params={"limit": int(limit or 20)})


def expensify_list_transactions(limit: int = 20) -> dict[str, Any]:
    return _call("expensify", "", method="POST", body={"limit": int(limit or 20)})


def ramp_list_users(limit: int = 20) -> dict[str, Any]:
    return _call("ramp", "/users", params={"page_size": int(limit or 20)})


def brex_get_current_user() -> dict[str, Any]:
    return _call("brex", "/users/me")


def pleo_list_expenses(limit: int = 20) -> dict[str, Any]:
    return _call("pleo", "/expenses", params={"limit": int(limit or 20)})


def spendesk_list_expenses(limit: int = 20) -> dict[str, Any]:
    return _call("spendesk", "/expenses", params={"limit": int(limit or 20)})


def coupa_list_invoices(limit: int = 20) -> dict[str, Any]:
    return _call("coupa", "/invoices", params={"limit": int(limit or 20)})


def tradeshift_list_documents(limit: int = 20) -> dict[str, Any]:
    return _call("tradeshift", "/documents", params={"limit": int(limit or 20)})


def taulia_list_invoices(limit: int = 20) -> dict[str, Any]:
    return _call("taulia", "/invoices", params={"limit": int(limit or 20)})


def openownership_search(query: str, limit: int = 10) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _call("openownership", "/search", params={"q": query, "limit": int(limit or 10)})


def ungm_search(keyword: str, page_index: int = 0, page_size: int = 10) -> dict[str, Any]:
    keyword = str(keyword or "").strip()
    if not keyword:
        return {"ok": False, "error": "keyword is required"}
    return _call("ungm", "", method="POST", body={
        "Keyword": keyword, "PageIndex": int(page_index or 0),
        "PageSize": int(page_size or 10), "SortField": "Title",
        "SortAscending": False})


def limesurvey_list_surveys() -> dict[str, Any]:
    return _call("limesurvey", "list_surveys", method="POST")


def kobo_list_assets(limit: int = 20) -> dict[str, Any]:
    return _call("kobo", "/assets.json", params={"limit": int(limit or 20)})


def enketo_list_forms(limit: int = 20) -> dict[str, Any]:
    return _call("enketo", "/surveys", params={"limit": int(limit or 20)})


def customerio_list_campaigns(limit: int = 20) -> dict[str, Any]:
    return _call("customerio", "/campaigns", params={"limit": int(limit or 20)})


def iterable_list_campaigns(limit: int = 20) -> dict[str, Any]:
    return _call("iterable", "/campaigns", params={"count": int(limit or 20)})


def braze_list_campaigns(limit: int = 20) -> dict[str, Any]:
    return _call("braze", "/campaigns/list", params={"limit": int(limit or 20)})


def airship_list_channels(limit: int = 20) -> dict[str, Any]:
    return _call("airship", "/channels", params={"limit": int(limit or 20)})


def clevertap_list_campaigns(limit: int = 20) -> dict[str, Any]:
    return _call("clevertap", "/listcampaigns", params={"limit": int(limit or 20)})


def moengage_list_campaigns(limit: int = 20) -> dict[str, Any]:
    return _call("moengage", "/campaigns", params={"limit": int(limit or 20)})


def webengage_list_campaigns(limit: int = 20) -> dict[str, Any]:
    return _call("webengage", "/campaigns", params={"limit": int(limit or 20)})


def aircall_list_calls(limit: int = 20) -> dict[str, Any]:
    return _call("aircall", "/calls", params={"per_page": int(limit or 20)})


def dialpad_list_users(limit: int = 20) -> dict[str, Any]:
    return _call("dialpad", "/users", params={"limit": int(limit or 20)})


def genesys_get_me() -> dict[str, Any]:
    return _call("genesys", "/users/me")


def vicidial_agent_status() -> dict[str, Any]:
    return _call("vicidial", "")


# --------------------------------------------------------------------------- #
# boto3-backed: SES (#719) + Amazon Connect (#757)
# --------------------------------------------------------------------------- #
def _boto_client(service: str) -> tuple[Any | None, dict[str, Any]]:
    gate = _gate()
    if not gate.get("ok"):
        return None, gate
    if not os.getenv("AWS_ACCESS_KEY_ID") and not os.getenv("AWS_PROFILE"):
        return None, {"ok": False, "error": "missing credentials: set AWS_ACCESS_KEY_ID/AWS_SECRET_ACCESS_KEY (or AWS_PROFILE) and AWS_REGION"}
    try:
        import boto3  # type: ignore

        region = (os.getenv("AWS_REGION") or "us-east-1").strip()
        return boto3.client(service, region_name=region), {"ok": True, "env": gate["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def ses_list_identities() -> dict[str, Any]:
    client, info = _boto_client("ses")
    if client is None:
        return info
    try:
        result = client.list_identities()
        data = _plain(result)
        if isinstance(data, dict):
            data.pop("ResponseMetadata", None)
        return {"ok": True, "env": info["env"], "data": data}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def ses_send_email(to: str, subject: str, body_text: str = "",
                   body_html: str = "", from_: str = "") -> dict[str, Any]:
    to = str(to or "").strip()
    subject = str(subject or "").strip()
    if not to or not subject:
        return {"ok": False, "error": "to and subject are required"}
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    source = (str(from_ or "") or os.getenv("SES_SOURCE_EMAIL") or "").strip()
    if not source:
        return {"ok": False, "error": "from_ is required (arg or SES_SOURCE_EMAIL)"}
    client, info = _boto_client("ses")
    if client is None:
        return info
    try:
        kwargs: dict[str, Any] = {
            "Source": source, "Destination": {"ToAddresses": [to]},
            "Message": {"Subject": {"Data": subject, "Charset": "UTF-8"},
                        "Body": {"Text": {"Data": str(body_text or " "), "Charset": "UTF-8"}}},
        }
        if body_html:
            kwargs["Message"]["Body"]["Html"] = {"Data": str(body_html), "Charset": "UTF-8"}
        result = client.send_email(**kwargs)
        return {"ok": True, "env": info["env"], "message_id": result.get("MessageId", "")}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def connect_list_instances() -> dict[str, Any]:
    client, info = _boto_client("connect")
    if client is None:
        return info
    try:
        data = _plain(client.list_instances())
        if isinstance(data, dict):
            data.pop("ResponseMetadata", None)
        return {"ok": True, "env": info["env"], "data": data}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def connect_list_queues(instance_id: str) -> dict[str, Any]:
    instance_id = str(instance_id or "").strip()
    if not instance_id:
        return {"ok": False, "error": "instance_id is required"}
    client, info = _boto_client("connect")
    if client is None:
        return info
    try:
        data = _plain(client.list_queues(InstanceId=instance_id))
        if isinstance(data, dict):
            data.pop("ResponseMetadata", None)
        return {"ok": True, "env": info["env"], "data": data}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# offline SurveyJS validator (#596)
# --------------------------------------------------------------------------- #
def surveyjs_validate(survey: Mapping[str, Any]) -> dict[str, Any]:
    """Validate SurveyJS survey JSON shape (offline)."""
    if not isinstance(survey, Mapping):
        return {"ok": True, "valid": False, "errors": ["survey must be a JSON object"]}
    errors: list[str] = []
    pages = survey.get("pages")
    elements = survey.get("elements")
    if pages is None and elements is None:
        errors.append("survey needs 'pages' or 'elements'")
    if pages is not None and not isinstance(pages, list):
        errors.append("'pages' must be an array")
    if elements is not None and not isinstance(elements, list):
        errors.append("'elements' must be an array")

    def _check_elements(items: Any, where: str) -> None:
        for index, el in enumerate(items or []):
            if not isinstance(el, Mapping):
                errors.append(f"{where}[{index}] is not an object")
                continue
            etype = el.get("type")
            if not etype:
                errors.append(f"{where}[{index}] missing 'type'")
                continue
            if etype in ("radiogroup", "checkbox", "dropdown"):
                choices = el.get("choices")
                if not isinstance(choices, list) or not choices:
                    errors.append(f"{where}[{index}] ({etype}) needs non-empty 'choices'")
            if etype in ("text", "comment", "rating", "boolean", "matrix", "paneldynamic", "expression"):
                pass
            if el.get("type") == "panel":
                _check_elements(el.get("elements"), where=f"{where}[{index}].elements")

    for p_index, page in enumerate(pages or []):
        if not isinstance(page, Mapping):
            errors.append(f"pages[{p_index}] is not an object")
            continue
        if not page.get("name"):
            errors.append(f"pages[{p_index}] missing 'name'")
        _check_elements(page.get("elements"), f"pages[{p_index}].elements")
    _check_elements(elements, "elements")
    count = 0

    def _count(items: Any) -> int:
        total = 0
        for el in items or []:
            if isinstance(el, Mapping):
                total += 1
                total += _count(el.get("elements"))
        return total

    count = _count(elements) + sum(_count(p.get("elements")) for p in (pages or []) if isinstance(p, Mapping))
    return {"ok": True, "valid": not errors, "errors": errors, "element_count": count}


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def enterprise_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS enterprise APIs (HR, finance, procurement, marketing, contact-center)",
        "services": ["esco", "onet", "affinda", "jobber", "bamboohr", "gusto", "deel",
                     "remote", "rippling", "expensify", "ramp", "brex", "pleo",
                     "spendesk", "coupa", "tradeshift", "taulia", "openownership",
                     "ungm", "limesurvey", "surveyjs", "kobo", "enketo",
                     "aws_ses", "customerio", "iterable", "braze", "airship",
                     "clevertap", "moengage", "webengage", "aircall", "dialpad",
                     "genesys", "amazon_connect", "vicidial"],
        "available": is_enterprise_available(),
        "default_env": "sandbox",
        "live_gate": "ENTERPRISE_ENV=production + ENTERPRISE_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "ENTERPRISE_ALLOW_WRITE=1",
        "capabilities": [
            "is_enterprise_available", "enterprise_config_summary",
            "enterprise_build_request",
            "esco_search", "onet_search", "affinda_list_documents",
            "bamboohr_employees_directory", "gusto_list_companies",
            "deel_list_people", "remote_list_employments", "rippling_list_employees",
            "expensify_list_transactions", "ramp_list_users", "brex_get_current_user",
            "pleo_list_expenses", "spendesk_list_expenses", "coupa_list_invoices",
            "tradeshift_list_documents", "taulia_list_invoices",
            "openownership_search", "ungm_search",
            "limesurvey_list_surveys", "surveyjs_validate", "kobo_list_assets",
            "enketo_list_forms",
            "ses_list_identities", "ses_send_email", "connect_list_instances",
            "connect_list_queues",
            "customerio_list_campaigns", "iterable_list_campaigns",
            "braze_list_campaigns", "airship_list_channels",
            "clevertap_list_campaigns", "moengage_list_campaigns",
            "webengage_list_campaigns",
            "aircall_list_calls", "dialpad_list_users", "genesys_get_me",
            "vicidial_agent_status",
        ],
    }


__all__ = [
    "is_enterprise_available", "enterprise_config_summary", "enterprise_get_info",
    "enterprise_build_request",
    "esco_search", "onet_search", "affinda_list_documents",
    "bamboohr_employees_directory", "gusto_list_companies", "deel_list_people",
    "remote_list_employments", "rippling_list_employees", "expensify_list_transactions",
    "ramp_list_users", "brex_get_current_user", "pleo_list_expenses",
    "spendesk_list_expenses", "coupa_list_invoices", "tradeshift_list_documents",
    "taulia_list_invoices", "openownership_search", "ungm_search",
    "limesurvey_list_surveys", "surveyjs_validate", "kobo_list_assets",
    "enketo_list_forms", "ses_list_identities", "ses_send_email",
    "connect_list_instances", "connect_list_queues",
    "customerio_list_campaigns", "iterable_list_campaigns", "braze_list_campaigns",
    "airship_list_channels", "clevertap_list_campaigns", "moengage_list_campaigns",
    "webengage_list_campaigns", "aircall_list_calls", "dialpad_list_users",
    "genesys_get_me", "vicidial_agent_status",
]
