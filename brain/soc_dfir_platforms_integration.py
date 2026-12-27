"""SOC / DFIR / appsec platforms for OKTIMAS — rows #387–#463 remaining subset.

Clean-room native REST clients + offline rule parsing (no upstream code copied).

| Row | Platform | Binding | Endpoint |
|---|---|---|---|
| 387 | DFIR ORC | note (CLI tool) — presence only | — |
| 388 | Velociraptor | clean-room REST builder | ``{base}/api/v1/GetClients`` |
| 389 | GRR | clean-room REST builder | ``{base}/api/v2/clients`` |
| 391 | Wazuh | clean-room REST (JWT) | ``/security/user/authenticate``, ``/agents`` |
| 392 | Security Onion | clean-room REST builder | ``{base}/api/...`` |
| 400 | Cuckoo | clean-room REST builder | ``{base}/api/v1/...`` |
| 406 | Timesketch | clean-room REST | ``{base}/api/v1/sketches/`` |
| 407 | Cortex (TheHive) | clean-room REST builder | ``{base}/api/analyzer/`` |
| 408 | SpiderFoot | clean-room REST builder | ``{base}/api/v1/...`` |
| 421 | DefectDojo | clean-room REST | ``{base}/api/v2/findings/``, ``/products/`` |
| 422 | Faraday | clean-room REST builder | ``{base}/api/v3/...`` |
| 432 | FOSSology | clean-room REST builder | ``{base}/api/v1/...`` |
| 463 | Elastic detection rules | offline YAML rules parser | repo ``elastic/detection-rules`` |

Safety
------
* Import never blocked; missing httpx => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``SOCPLAT_ENV=sandbox``). Production double-gated:
  ``SOCPLAT_ENV=production`` + ``SOCPLAT_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PUT/DELETE) require ``SOCPLAT_ALLOW_WRITE=1``.
* Secrets only from env; never logged.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.socplat")

_REPOS = {
    "velociraptor": "https://github.com/Velocidex/velociraptor",
    "grr": "https://github.com/google/grr",
    "wazuh": "https://github.com/wazuh/wazuh",
    "securityonion": "https://github.com/Security-Onion-Solutions/securityonion",
    "cuckoo": "https://github.com/cuckoosandbox/cuckoo",
    "timesketch": "https://github.com/log2timeline/timesketch",
    "cortex": "https://github.com/TheHive-Project/Cortex-Analyzers",
    "spiderfoot": "https://github.com/smicallef/spiderfoot",
    "defectdojo": "https://github.com/DefectDojo/django-DefectDojo",
    "faraday": "https://github.com/infobyte/faraday",
    "fossology": "https://github.com/fossology/fossology",
    "elastic_rules": "https://github.com/elastic/detection-rules",
}
_ENV_KEYS = ("SOCPLAT_ENV", "SOCPLAT_ALLOW_LIVE", "SOCPLAT_ALLOW_WRITE",
             "WAZUH_URL", "WAZUH_USER", "WAZUH_PASSWORD",
             "VELOCIRAPTOR_URL", "VELOCIRAPTOR_API_CONFIG",
             "GRR_URL", "GRR_API_TOKEN",
             "TIMESKETCH_URL", "TIMESKETCH_TOKEN",
             "DEFECTDOJO_URL", "DEFECTDOJO_TOKEN",
             "CORTEX_URL", "CORTEX_TOKEN",
             "SPIDERFOOT_URL", "SPIDERFOOT_API_KEY",
             "SECURITYONION_URL", "SECURITYONION_TOKEN",
             "CUCKOO_URL", "CUCKOO_TOKEN",
             "FARADAY_URL", "FARADAY_TOKEN",
             "FOSSOLOGY_URL", "FOSSOLOGY_TOKEN")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_soc_dfir_platforms_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("SOCPLAT_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "SOCPLAT_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("SOCPLAT_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production SOC platform refused: set SOCPLAT_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("SOCPLAT_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set SOCPLAT_ALLOW_WRITE=1"}
    return {"ok": True, "env": env}


def soc_dfir_config_summary() -> dict[str, Any]:
    env = (os.getenv("SOCPLAT_ENV") or "sandbox").strip().lower()
    keys = ["WAZUH_URL", "VELOCIRAPTOR_URL", "GRR_URL", "TIMESKETCH_URL",
            "DEFECTDOJO_URL", "CORTEX_URL", "SPIDERFOOT_URL", "SECURITYONION_URL",
            "CUCKOO_URL", "FARADAY_URL", "FOSSOLOGY_URL"]
    return {"env": env,
            "configured": {k: bool(os.getenv(k)) for k in keys},
            "live_gate": "SOCPLAT_ENV=production + SOCPLAT_ALLOW_LIVE=1 (Tier 3)",
            "write_gate": "SOCPLAT_ALLOW_WRITE=1"}


def _http(method: str, url: str, *, headers: Mapping[str, str] | None = None,
          params: Mapping[str, Any] | None = None, json_body: Any = None,
          form: Mapping[str, Any] | None = None,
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
                                      json=json_body,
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


def _bearer_builder(platform: str, url_env: str, token_env: str, path: str,
                    params: Mapping[str, Any] | None = None,
                    method: str = "GET", body: Any = None, extra_headers: Mapping[str, str] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv(url_env) or "").strip().rstrip("/")
    token = (os.getenv(token_env) or "").strip()
    if not base or not token:
        return {"ok": False, "error": f"missing credentials: set {url_env} and {token_env}"}
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = base + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
    if extra_headers:
        headers.update({str(k): str(v) for k, v in extra_headers.items()})
    if body is not None:
        headers["Content-Type"] = "application/json"
    return {"ok": True, "platform": platform, "method": str(method or "GET").upper(),
            "url": url, "headers": headers, "body": body}


# --------------------------------------------------------------------------- #
# Wazuh (#391) — JWT auth
# --------------------------------------------------------------------------- #
def wazuh_build_request(path: str, token: str = "", params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("WAZUH_URL") or "").strip().rstrip("/")
    if not base:
        return {"ok": False, "error": "missing credentials: set WAZUH_URL"}
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = base + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return {"ok": True, "url": url, "headers": headers}


def wazuh_authenticate() -> dict[str, Any]:
    base = (os.getenv("WAZUH_URL") or "").strip().rstrip("/")
    user = (os.getenv("WAZUH_USER") or "").strip()
    password = os.getenv("WAZUH_PASSWORD") or ""
    if not base or not user or not password:
        return {"ok": False,
                "error": "missing credentials: set WAZUH_URL, WAZUH_USER and WAZUH_PASSWORD"}
    # Wazuh uses Basic auth for authenticate
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    gate = _gate()
    if not gate.get("ok"):
        return gate
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.get(base + "/security/user/authenticate", auth=(user, password))
        data: Any = response.json()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    token = None
    if isinstance(data, dict):
        token = (data.get("data") or {}).get("token") if isinstance(data.get("data"), dict) else data.get("token")
    if not response.is_success or not token:
        return {"ok": False, "status": response.status_code,
                "error": f"HTTP {response.status_code}" if not response.is_success else "no token in response"}
    return {"ok": True, "env": gate["env"], "token": token}


def wazuh_list_agents(limit: int = 20) -> dict[str, Any]:
    auth = wazuh_authenticate()
    if not auth.get("ok"):
        return auth
    built = wazuh_build_request("/agents", auth["token"], {"limit": int(limit or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


# --------------------------------------------------------------------------- #
# Generic builder-backed platforms
# --------------------------------------------------------------------------- #
def velociraptor_build_request(path: str = "/api/v1/GetClients",
                               params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("VELOCIRAPTOR_URL") or "").strip().rstrip("/")
    if not base:
        return {"ok": False, "error": "missing credentials: set VELOCIRAPTOR_URL"}
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = base + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "platform": "velociraptor", "method": "GET", "url": url,
            "headers": {"Accept": "application/json"},
            "note": "Velociraptor API config (api.config.yaml) needed for auth; call via gRPC/HTTP gateway"}


def grr_build_request(path: str = "/api/v2/clients",
                      params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _bearer_builder("grr", "GRR_URL", "GRR_API_TOKEN", path, params)


def timesketch_build_request(path: str = "/api/v1/sketches/",
                             params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _bearer_builder("timesketch", "TIMESKETCH_URL", "TIMESKETCH_TOKEN", path, params)


def timesketch_list_sketches() -> dict[str, Any]:
    built = timesketch_build_request()
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


def defectdojo_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("DEFECTDOJO_URL") or "").strip().rstrip("/")
    token = (os.getenv("DEFECTDOJO_TOKEN") or "").strip()
    if not base or not token:
        return {"ok": False, "error": "missing credentials: set DEFECTDOJO_URL and DEFECTDOJO_TOKEN"}
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = base + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "platform": "defectdojo", "url": url,
            "headers": {"Authorization": f"Token {token}", "Accept": "application/json"}}


def defectdojo_list_findings(limit: int = 20) -> dict[str, Any]:
    built = defectdojo_build_request("/api/v2/findings/", {"limit": int(limit or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


def defectdojo_list_products(limit: int = 20) -> dict[str, Any]:
    built = defectdojo_build_request("/api/v2/products/", {"limit": int(limit or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


def cortex_build_request(path: str = "/api/analyzer/",
                         params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _bearer_builder("cortex", "CORTEX_URL", "CORTEX_TOKEN", path, params)


def spiderfoot_build_request(path: str = "/api/v1/scans",
                             params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("SPIDERFOOT_URL") or "").strip().rstrip("/")
    key = (os.getenv("SPIDERFOOT_API_KEY") or "").strip()
    if not base:
        return {"ok": False, "error": "missing credentials: set SPIDERFOOT_URL"}
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = base + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Accept": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    return {"ok": True, "platform": "spiderfoot", "url": url, "headers": headers}


def securityonion_build_request(path: str = "/api/",
                                params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _bearer_builder("securityonion", "SECURITYONION_URL", "SECURITYONION_TOKEN", path, params)


def cuckoo_build_request(path: str = "/api/v1/tasks/",
                         params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("CUCKOO_URL") or "").strip().rstrip("/")
    if not base:
        return {"ok": False, "error": "missing credentials: set CUCKOO_URL"}
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = base + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    headers = {"Accept": "application/json"}
    token = (os.getenv("CUCKOO_TOKEN") or "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return {"ok": True, "platform": "cuckoo", "url": url, "headers": headers}


def faraday_build_request(path: str = "/api/v3/ws",
                          params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _bearer_builder("faraday", "FARADAY_URL", "FARADAY_TOKEN", path, params)


def fossology_build_request(path: str = "/api/v1/uploads",
                            params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return _bearer_builder("fossology", "FOSSOLOGY_URL", "FOSSOLOGY_TOKEN", path, params)


# --------------------------------------------------------------------------- #
# Elastic detection rules (#463) — offline YAML rules parser
# --------------------------------------------------------------------------- #
def elastic_rules_parse_yaml(text: str) -> dict[str, Any]:
    """Parse one Elastic detection-rule YAML text -> summary dict."""
    import yaml  # type: ignore

    try:
        data = yaml.safe_load(str(text or ""))
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    if not isinstance(data, Mapping):
        return {"ok": False, "error": "rule YAML must be a mapping"}
    issues = []
    if not data.get("rule_id"):
        issues.append("missing rule_id")
    if not data.get("name"):
        issues.append("missing name")
    if not data.get("query"):
        issues.append("missing query")
    lang = data.get("language")
    if lang not in ("eql", "kuery", "lucene", "esql", "sql", None):
        issues.append(f"unusual language {lang!r}")
    severity = data.get("severity")
    if severity not in ("low", "medium", "high", "critical", None):
        issues.append(f"unusual severity {severity!r}")
    return {"ok": True, "valid": not issues, "issues": issues,
            "rule": {"rule_id": data.get("rule_id", ""), "name": data.get("name", ""),
                     "language": lang or "", "severity": severity or "",
                     "risk_score": data.get("risk_score"),
                     "query": str(data.get("query") or "")[:300],
                     "tags": data.get("tags") or []}}


def elastic_rules_analyze_directory(directory: str, limit: int = 200) -> dict[str, Any]:
    """Parse a directory of Elastic detection rule YAML files (offline)."""
    import os as _os

    directory = str(directory or "").strip()
    if not directory or not _os.path.isdir(directory):
        return {"ok": False, "error": "directory not found"}
    files: list[str] = []
    rules: list[dict[str, Any]] = []
    invalid = 0
    for root, _dirs, names in _os.walk(directory):
        for name in sorted(names):
            if not name.lower().endswith((".yml", ".yaml")):
                continue
            path = _os.path.join(root, name)
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            except Exception:
                continue
            parsed = elastic_rules_parse_yaml(text)
            if not parsed.get("ok"):
                continue
            if parsed.get("rule", {}).get("rule_id"):
                files.append(_os.path.relpath(path, directory))
                rules.append(parsed["rule"])
                if not parsed.get("valid"):
                    invalid += 1
            if len(rules) >= int(limit or 200):
                break
        if len(rules) >= int(limit or 200):
            break
    severities: dict[str, int] = {}
    for rule in rules:
        sev = rule.get("severity") or "unknown"
        severities[sev] = severities.get(sev, 0) + 1
    return {"ok": True, "rule_count": len(rules), "invalid_count": invalid,
            "severities": severities, "files": files[:50], "rules": rules[:50]}


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def soc_dfir_platforms_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS SOC / DFIR / AppSec platforms",
        "rows": {
            "387": "DFIR ORC (CLI; note only)", "388": "Velociraptor (REST builder)",
            "389": "GRR (REST builder)", "391": "Wazuh (JWT REST)",
            "392": "Security Onion (REST builder)", "400": "Cuckoo (REST builder)",
            "406": "Timesketch (REST)", "407": "Cortex (REST builder)",
            "408": "SpiderFoot (REST builder)", "421": "DefectDojo (REST)",
            "422": "Faraday (REST builder)", "432": "FOSSology (REST builder)",
            "463": "Elastic detection rules (offline YAML parser)",
        },
        "repos": dict(_REPOS),
        "available": is_soc_dfir_platforms_available(),
        "default_env": "sandbox",
        "live_gate": "SOCPLAT_ENV=production + SOCPLAT_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "SOCPLAT_ALLOW_WRITE=1",
        "capabilities": [
            "is_soc_dfir_platforms_available", "soc_dfir_config_summary",
            "wazuh_build_request", "wazuh_authenticate", "wazuh_list_agents",
            "velociraptor_build_request", "grr_build_request",
            "timesketch_build_request", "timesketch_list_sketches",
            "defectdojo_build_request", "defectdojo_list_findings",
            "defectdojo_list_products",
            "cortex_build_request", "spiderfoot_build_request",
            "securityonion_build_request", "cuckoo_build_request",
            "faraday_build_request", "fossology_build_request",
            "elastic_rules_parse_yaml", "elastic_rules_analyze_directory",
        ],
    }


__all__ = [
    "is_soc_dfir_platforms_available", "soc_dfir_config_summary", "soc_dfir_platforms_get_info",
    "wazuh_build_request", "wazuh_authenticate", "wazuh_list_agents",
    "velociraptor_build_request", "grr_build_request",
    "timesketch_build_request", "timesketch_list_sketches",
    "defectdojo_build_request", "defectdojo_list_findings", "defectdojo_list_products",
    "cortex_build_request", "spiderfoot_build_request",
    "securityonion_build_request", "cuckoo_build_request",
    "faraday_build_request", "fossology_build_request",
    "elastic_rules_parse_yaml", "elastic_rules_analyze_directory",
]
