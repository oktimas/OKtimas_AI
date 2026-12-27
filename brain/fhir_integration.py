"""FHIR integration for OKTIMAS — rows #541–#551 (FHIR R4).

Two layers:
1. **Validation** — official ``fhir.resources`` (PyPI) models (R4/R4B/R5) se
   resource validate hota hai (offline).
2. **REST client** — clean-room FHIR R4 REST client (httpx) for
   HAPI FHIR / Microsoft FHIR Server / OpenEMR / OpenMRS FHIR endpoints:
   * ``GET  {base}/metadata``              (CapabilityStatement)
   * ``GET  {base}/{Type}?params``         (search)
   * ``GET  {base}/{Type}/{id}``           (read)
   * ``POST {base}/{Type}``                (create — write gate)
   Auth: ``Authorization: Bearer <token>`` (optional; OAuth2/SMART tokens).

Safety
------
* Import never blocked; missing httpx/fhir.resources => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``FHIR_ENV=sandbox``). Production double-gated:
  ``FHIR_ENV=production`` + ``FHIR_ALLOW_LIVE=1`` (Tier 3 — PHI!).
* Write (POST/PUT) requires ``FHIR_ALLOW_WRITE=1``.
* Token only from env ``FHIR_ACCESS_TOKEN``; never logged.
* **PHI note:** patient data privacy-critical hai — production gate Tier 3,
  logs mein payload kabhi print nahi hota.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Mapping
from urllib.parse import urlencode

_logger = logging.getLogger("oktimas.fhir")

_ENV_KEYS = ("FHIR_BASE_URL", "FHIR_ACCESS_TOKEN", "FHIR_ENV",
             "FHIR_ALLOW_LIVE", "FHIR_ALLOW_WRITE")
_KNOWN_RESOURCES = (
    "Patient", "Observation", "Condition", "Encounter", "MedicationRequest",
    "MedicationStatement", "Practitioner", "Organization", "DiagnosticReport",
    "AllergyIntolerance", "Procedure", "Immunization", "Location", "DocumentReference",
)


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _fhir_resources() -> Any | None:
    try:
        import fhir  # type: ignore
        return fhir
    except Exception:  # pragma: no cover
        return None


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_fhir_available() -> bool:
    return _fhir_resources() is not None and _httpx() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version("fhir.resources")
    except Exception:
        return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("FHIR_ENV") or "sandbox").strip().lower()
    base = (os.getenv("FHIR_BASE_URL") or "").strip().rstrip("/")
    token = (os.getenv("FHIR_ACCESS_TOKEN") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "FHIR_ENV must be 'sandbox' or 'production', got %r" % env}
    if not base:
        return {"ok": False, "env": env,
                "error": "missing credentials: set FHIR_BASE_URL"}
    if env == "production" and os.getenv("FHIR_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": ("production FHIR refused: set FHIR_ALLOW_LIVE=1 "
                          "(Tier 3 — PHI; sandbox is the default)")}
    if require_write and os.getenv("FHIR_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set FHIR_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "base": base, "token": token}


def fhir_config_summary() -> dict[str, Any]:
    env = (os.getenv("FHIR_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "base_url_present": bool(os.getenv("FHIR_BASE_URL")),
        "access_token_present": bool(os.getenv("FHIR_ACCESS_TOKEN")),
        "live_gate": "FHIR_ENV=production + FHIR_ALLOW_LIVE=1 (Tier 3 PHI)",
        "write_gate": "FHIR_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


# --------------------------------------------------------------------------- #
# validation via fhir.resources
# --------------------------------------------------------------------------- #
def fhir_validate_resource(resource: Mapping[str, Any]) -> dict[str, Any]:
    """Validate a FHIR resource dict using official ``fhir.resources`` models."""
    if not isinstance(resource, Mapping):
        return {"ok": True, "valid": False, "errors": ["resource must be an object"]}
    rtype = str(resource.get("resourceType") or "").strip()
    if not rtype:
        return {"ok": True, "valid": False, "errors": ["resourceType is required"]}
    try:
        import importlib

        module = importlib.import_module("fhir.resources." + rtype.lower())
        model = getattr(module, rtype, None)
        if model is None:
            return {"ok": False, "error": f"no fhir.resources model for {rtype!r}"}
    except Exception as exc:
        return {"ok": False, "error": f"model import failed for {rtype!r}: {type(exc).__name__}: {exc}"}
    try:
        parsed = model.model_validate(dict(resource))
        return {"ok": True, "valid": True, "errors": [],
                "resource_type": rtype,
                "normalised": parsed.model_dump(exclude_none=True)}
    except Exception as exc:
        errors = [str(exc)[:1000]]
        try:
            details = getattr(exc, "errors", None)
            if callable(details):
                errors = [str(e)[:500] for e in details()[:20]]
        except Exception:
            pass
        return {"ok": True, "valid": False, "errors": errors, "resource_type": rtype}


# --------------------------------------------------------------------------- #
# REST client (clean-room)
# --------------------------------------------------------------------------- #
def fhir_build_request(method: str, path: str, *, params: Mapping[str, Any] | None = None,
                       body: Any = None, require_write: bool = False) -> dict[str, Any]:
    state = _env_state(require_write=require_write or str(method).upper() in ("POST", "PUT"))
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
    headers = {"Accept": "application/fhir+json"}
    if state.get("token"):
        headers["Authorization"] = f"Bearer {state['token']}"
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/fhir+json"
        payload = json.dumps(body, separators=(",", ":"))
    return {"ok": True, "method": str(method or "GET").upper(), "url": url,
            "headers": headers, "body": payload, "env": state["env"]}


def _call(method: str, path: str, *, params: Mapping[str, Any] | None = None,
          body: Any = None, require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    built = fhir_build_request(method, path, params=params, body=body,
                               require_write=require_write)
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
                           "env": built["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


def fhir_get_metadata() -> dict[str, Any]:
    """GET /metadata — CapabilityStatement (server FHIR version, resources)."""
    return _call("GET", "/metadata")


def fhir_search(resource_type: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    resource_type = str(resource_type or "").strip()
    if not resource_type:
        return {"ok": False, "error": "resource_type is required"}
    return _call("GET", f"/{resource_type}", params=params)


def fhir_read(resource_type: str, resource_id: str) -> dict[str, Any]:
    resource_type = str(resource_type or "").strip()
    resource_id = str(resource_id or "").strip()
    if not resource_type or not resource_id:
        return {"ok": False, "error": "resource_type and resource_id are required"}
    return _call("GET", f"/{resource_type}/{resource_id}")


def fhir_create(resource: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(resource, Mapping):
        return {"ok": False, "error": "resource must be an object"}
    rtype = str(resource.get("resourceType") or "").strip()
    if not rtype:
        return {"ok": False, "error": "resourceType is required"}
    return _call("POST", f"/{rtype}", body=dict(resource), require_write=True)


def fhir_patient_search(family: str = "", identifier: str = "", count: int = 10) -> dict[str, Any]:
    params: dict[str, Any] = {"_count": int(count or 10)}
    if family:
        params["family"] = str(family)
    if identifier:
        params["identifier"] = str(identifier)
    return fhir_search("Patient", params)


def fhir_observation_search(patient: str = "", code: str = "", count: int = 10) -> dict[str, Any]:
    params: dict[str, Any] = {"_count": int(count or 10)}
    if patient:
        params["patient"] = str(patient)
    if code:
        params["code"] = str(code)
    return fhir_search("Observation", params)


def fhir_get_info() -> dict[str, Any]:
    return {
        "name": "FHIR R4 (HAPI FHIR / Microsoft FHIR / OpenEMR / OpenMRS FHIR)",
        "license": "clean-room REST client + official fhir.resources (validation)",
        "package": "fhir.resources",
        "package_version": _package_version(),
        "available": is_fhir_available(),
        "known_resources": list(_KNOWN_RESOURCES),
        "env_required": ["FHIR_BASE_URL"],
        "env_present": {
            "FHIR_BASE_URL": bool(os.getenv("FHIR_BASE_URL")),
            "FHIR_ACCESS_TOKEN": bool(os.getenv("FHIR_ACCESS_TOKEN")),
        },
        "default_env": "sandbox",
        "live_gate": "FHIR_ENV=production + FHIR_ALLOW_LIVE=1 (Tier 3 PHI)",
        "write_gate": "FHIR_ALLOW_WRITE=1",
        "capabilities": [
            "is_fhir_available",
            "fhir_config_summary",
            "fhir_validate_resource",
            "fhir_build_request",
            "fhir_get_metadata",
            "fhir_search",
            "fhir_read",
            "fhir_create",
            "fhir_patient_search",
            "fhir_observation_search",
        ],
    }


# --------------------------------------------------------------------------- #
# 600-list #387 — offline FHIR JSON parser (independent, no code copied)
# RESTORED 2026-12-21: this module was replaced by the FHIR R4 validator
# (#541-#551) and the #387 registry tools broke. Both layers now live here.
# --------------------------------------------------------------------------- #
REPO = "https://github.com/HL7/fhir"
LICENSE = "NOASSERTION (HL7 FHIR specification; free to implement)"
MAX_TEXT = 20_000_000
_BIRTHDATE_RE = __import__("re").compile(r"^\d{4}-\d{2}-\d{2}$")


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def _load(payload: Any) -> dict[str, Any]:
    if isinstance(payload, str):
        if len(payload) > MAX_TEXT:
            return {"ok": False, "error": "payload too large"}
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {type(exc).__name__}"}
    else:
        data = payload
    if not isinstance(data, Mapping):
        return {"ok": False, "error": "payload must be a JSON object"}
    return {"ok": True, "data": data}


def parse_bundle(payload: Any) -> dict[str, Any]:
    """Parse a FHIR Bundle JSON (resource-type counts) offline."""
    loaded = _load(payload)
    if not loaded.get("ok"):
        return loaded
    data = loaded["data"]
    if _text(data.get("resourceType"), 40) != "Bundle":
        return {"ok": False, "error": "resourceType must be Bundle"}
    entries = data.get("entry") if isinstance(data.get("entry"), list) else []
    by_type: dict[str, int] = {}
    for entry in entries:
        if isinstance(entry, Mapping) and isinstance(entry.get("resource"), Mapping):
            kind = _text(entry["resource"].get("resourceType"), 40)
            if kind:
                by_type[kind] = by_type.get(kind, 0) + 1
    return {"ok": True, "type": _text(data.get("type"), 40),
            "entries": len(entries), "by_type": by_type}


def validate_patient(payload: Any) -> dict[str, Any]:
    """Validate a FHIR Patient resource's required fields offline."""
    loaded = _load(payload)
    if not loaded.get("ok"):
        return loaded
    data = loaded["data"]
    if _text(data.get("resourceType"), 40) != "Patient":
        return {"ok": False, "error": "resourceType must be Patient"}
    problems: list[str] = []
    names = data.get("name")
    if not isinstance(names, list) or not any(isinstance(n, Mapping) and
                                              (_text(n.get("family")) or
                                               any(_text(g) for g in (n.get("given") or [])))
                                              for n in names):
        problems.append("name: at least one name with family or given is required")
    birth = _text(data.get("birthDate"), 40)
    has_birthdate = False
    if birth:
        if _BIRTHDATE_RE.match(birth):
            has_birthdate = True
        else:
            problems.append("birthDate must be YYYY-MM-DD")
    gender = _text(data.get("gender"), 20)
    if gender and gender not in ("male", "female", "other", "unknown"):
        problems.append("gender must be male|female|other|unknown")
    return {"ok": not problems, "problems": problems,
            "has_birthdate": has_birthdate, "id": _text(data.get("id"), 120)}


def observation_summary(payload: Any) -> dict[str, Any]:
    """Summarise a FHIR Observation (code/value/unit/status) offline."""
    loaded = _load(payload)
    if not loaded.get("ok"):
        return loaded
    data = loaded["data"]
    if _text(data.get("resourceType"), 40) != "Observation":
        return {"ok": False, "error": "resourceType must be Observation"}
    code_obj = data.get("code") if isinstance(data.get("code"), Mapping) else {}
    code = _text(code_obj.get("text"), 200)
    if not code:
        coding = code_obj.get("coding") if isinstance(code_obj.get("coding"), list) else []
        for item in coding:
            if isinstance(item, Mapping) and _text(item.get("display")):
                code = _text(item.get("display"), 200)
                break
    quantity = data.get("valueQuantity") if isinstance(data.get("valueQuantity"), Mapping) else {}
    return {"ok": True, "id": _text(data.get("id"), 120),
            "status": _text(data.get("status"), 40), "code": code,
            "value": quantity.get("value"), "unit": _text(quantity.get("unit"), 80),
            "effective": _text(data.get("effectiveDateTime"), 60)}


def info() -> dict[str, Any]:
    return {
        "number": 387,
        "name": "FHIR",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": "GitHub API NOASSERTION; independent parser",
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_bundle", "validate_patient", "observation_summary", "info"],
        "native_tools": ["fhir_bundle", "fhir_patient", "fhir_observation", "fhir_info"],
        "note": "independent FHIR JSON parser; R4 REST client + validator in fhir_* functions",
    }


def tool_bundle(payload: Any) -> dict[str, Any]:
    return parse_bundle(payload)


def tool_patient(payload: Any) -> dict[str, Any]:
    return validate_patient(payload)


def tool_observation(payload: Any) -> dict[str, Any]:
    return observation_summary(payload)


def tool_info() -> dict[str, Any]:
    return info()


__all__ = [
    "is_fhir_available",
    "fhir_get_info",
    "fhir_config_summary",
    "fhir_validate_resource",
    "fhir_build_request",
    "fhir_get_metadata",
    "fhir_search",
    "fhir_read",
    "fhir_create",
    "fhir_patient_search",
    "fhir_observation_search",
    "parse_bundle",
    "validate_patient",
    "observation_summary",
    "info",
    "tool_bundle",
    "tool_patient",
    "tool_observation",
    "tool_info",
]
