"""Health / clinical / DICOM integrations for OKTIMAS — rows #543–#572 subset.

| Row | Platform | Binding |
|---|---|---|
| 543 | GNU Health | REST builder (Bearer/Basic) |
| 544 | HospitalRun | REST builder (Bearer) |
| 545 | Bahmni | REST builder (OpenMRS REST + Basic) |
| 546 | VistA | RPC gateway builder |
| 550 | Firely .NET | note (FHIR servers covered by fhir_integration) |
| 552 | CDS Hooks | spec REST: discovery `GET /cds-services` + invoke `POST /cds-services/{id}` |
| 553 | OpenCDS | SOAP builder note |
| 555 | pynetdicom | **real DICOM C-ECHO** via pynetdicom 3.0.4 (network-gated) |
| 556 | Orthanc | REST `/system`, `/patients`, `/studies` (Basic) |
| 557–562 | dcm4che/GDCM/DCMTK/MITK/ITK/SimpleITK | **SimpleITK 2.6.0** real image reader (ITK); others CLI/notes |
| 565 | HAPI HL7 v2 | **real HL7 v2 pipe parser** (MSH/PID/OBX) + builder |
| 566 | Mirth Connect | REST `/api/channels`, `/api/servers` (Basic) |
| 567 | Snowstorm SNOMED | REST `/snowstorm/snomed-ct/browser/{branch}/...` |
| 568 | UMLS | REST `uts-ws.nlm.nih.gov/rest/search/current` (apiKey) |
| 569 | RxNorm | REST `rxnav.nlm.nih.gov/REST` |
| 570 | LOINC | NLM Clinical Tables API `clinicaltables.nlm.nih.gov/api/loinc_items/v3/search` |
| 571 | openFDA | REST `api.fda.gov/{endpoint}.json` |
| 572 | ClinicalTrials.gov | REST `clinicaltrials.gov/api/v2/studies` |

Safety
------
* Import never blocked; missing httpx/pynetdicom/SimpleITK => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``HEALTH_ENV=sandbox``). Production double-gated:
  ``HEALTH_ENV=production`` + ``HEALTH_ALLOW_LIVE=1`` (Tier 3 — PHI).
* DICOM network (C-ECHO) gate: ``HEALTH_ALLOW_NETWORK=1`` or ``allow_network=True``.
* Writes require ``HEALTH_ALLOW_WRITE=1``.
* Secrets only from env; PHI payloads never logged.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.health")

_ENV_KEYS = ("HEALTH_ENV", "HEALTH_ALLOW_LIVE", "HEALTH_ALLOW_WRITE", "HEALTH_ALLOW_NETWORK",
             "GNUHEALTH_URL", "GNUHEALTH_TOKEN", "HOSPITALRUN_URL", "HOSPITALRUN_TOKEN",
             "OPENMRS_URL", "OPENMRS_USERNAME", "OPENMRS_PASSWORD",
             "VISTA_URL", "VISTA_TOKEN", "OPENCELL_URL",
             "ORTHANC_URL", "ORTHANC_USER", "ORTHANC_PASSWORD",
             "MIRTH_URL", "MIRTH_USERNAME", "MIRTH_PASSWORD",
             "SNOWSTORM_URL", "UMLS_API_KEY", "RXNORM_URL", "LOINC_URL",
             "OPENFDA_URL", "CLINICALTRIALS_URL")


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_health_apis_available() -> bool:
    return _httpx() is not None


def _gate(require_write: bool = False, require_network: bool = False) -> dict[str, Any]:
    env = (os.getenv("HEALTH_ENV") or "sandbox").strip().lower()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "HEALTH_ENV must be 'sandbox' or 'production', got %r" % env}
    if env == "production" and os.getenv("HEALTH_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production health API refused: set HEALTH_ALLOW_LIVE=1 (Tier 3 — PHI)"}
    if require_write and os.getenv("HEALTH_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env, "error": "write refused: set HEALTH_ALLOW_WRITE=1"}
    if require_network and os.getenv("HEALTH_ALLOW_NETWORK") != "1":
        return {"ok": False, "env": env, "network": True,
                "error": "network access refused: set HEALTH_ALLOW_NETWORK=1 or pass allow_network=True"}
    return {"ok": True, "env": env}


def health_config_summary() -> dict[str, Any]:
    env = (os.getenv("HEALTH_ENV") or "sandbox").strip().lower()
    keys = ["GNUHEALTH_URL", "HOSPITALRUN_URL", "OPENMRS_URL", "VISTA_URL",
            "ORTHANC_URL", "MIRTH_URL", "UMLS_API_KEY"]
    return {"env": env,
            "configured": {k: bool(os.getenv(k)) for k in keys},
            "default_public": {
                "snowstorm": "https://snowstorm.ihtsdotools.org/snowstorm/snomed-ct",
                "rxnorm": "https://rxnav.nlm.nih.gov/REST",
                "loinc": "https://clinicaltables.nlm.nih.gov/api/loinc_items/v3",
                "openfda": "https://api.fda.gov",
                "clinicaltrials": "https://clinicaltrials.gov/api/v2",
            },
            "live_gate": "HEALTH_ENV=production + HEALTH_ALLOW_LIVE=1 (Tier 3 — PHI)",
            "write_gate": "HEALTH_ALLOW_WRITE=1",
            "network_gate": "HEALTH_ALLOW_NETWORK=1"}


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


def _builder(platform: str, base: str, path: str = "",
             params: Mapping[str, Any] | None = None, method: str = "GET",
             headers: Mapping[str, str] | None = None,
             auth: tuple[str, str] | None = None) -> dict[str, Any]:
    gate = _gate(require_write=str(method).upper() in ("POST", "PUT", "DELETE"))
    if not gate.get("ok"):
        return gate
    if not base:
        return {"ok": False, "error": f"missing credentials: set base URL env for {platform}"}
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = base.rstrip("/") + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    hdrs = {"Accept": "application/json"}
    hdrs.update(dict(headers or {}))
    return {"ok": True, "platform": platform, "method": str(method or "GET").upper(),
            "url": url, "headers": hdrs, "auth": auth, "env": gate["env"]}


# --------------------------------------------------------------------------- #
# Platform builders (GNU Health, HospitalRun, Bahmni/OpenMRS, VistA, OpenCDS)
# --------------------------------------------------------------------------- #
def gnuhealth_build_request(path: str = "/api/v2/", params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    base = (os.getenv("GNUHEALTH_URL") or "").strip()
    token = (os.getenv("GNUHEALTH_TOKEN") or "").strip()
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return _builder("gnuhealth", base, path, params, headers=headers)


def hospitalrun_build_request(path: str = "/api/", params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    base = (os.getenv("HOSPITALRUN_URL") or "").strip()
    token = (os.getenv("HOSPITALRUN_TOKEN") or "").strip()
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return _builder("hospitalrun", base, path, params, headers=headers)


def bahmni_build_request(path: str = "/openmrs/ws/rest/v1/patient",
                         params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    base = (os.getenv("OPENMRS_URL") or "").strip()
    user = (os.getenv("OPENMRS_USERNAME") or "").strip()
    password = os.getenv("OPENMRS_PASSWORD") or ""
    auth = (user, password) if user else None
    return _builder("bahmni", base, path, params, auth=auth)


def openmrs_list_patients(query: str = "", limit: int = 10) -> dict[str, Any]:
    params = {"v": "full", "limit": int(limit or 10)}
    if query:
        params["q"] = query
    built = bahmni_build_request("/openmrs/ws/rest/v1/patient", params)
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"], auth=built["auth"])


def vista_build_request(path: str = "", params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    base = (os.getenv("VISTA_URL") or "").strip()
    token = (os.getenv("VISTA_TOKEN") or "").strip()
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return _builder("vista", base, path, params, headers=headers)


def opencds_build_request(path: str = "/opencds-decision-support-service") -> dict[str, Any]:
    base = (os.getenv("OPENCELL_URL") or "").strip()
    return _builder("opencds", base, path)


# --------------------------------------------------------------------------- #
# #552 CDS Hooks
# --------------------------------------------------------------------------- #
def cds_hooks_discovery(base_url: str) -> dict[str, Any]:
    base = str(base_url or "").strip()
    if not base:
        return {"ok": False, "error": "base_url is required (FHIR server with CDS services)"}
    return _http("GET", base.rstrip("/") + "/cds-services", headers={"Accept": "application/json"})


def cds_hooks_invoke(base_url: str, service_id: str, hook: str,
                     context: Mapping[str, Any] | None = None,
                     fhir_server: str = "", prefetch: Mapping[str, Any] | None = None) -> dict[str, Any]:
    base = str(base_url or "").strip()
    service_id = str(service_id or "").strip()
    hook = str(hook or "").strip()
    if not base or not service_id or not hook:
        return {"ok": False, "error": "base_url, service_id and hook are required"}
    gate = _gate(require_write=True)
    if not gate.get("ok"):
        return gate
    body: dict[str, Any] = {"hook": hook, "hookInstance": "oktimas-" + os.urandom(4).hex(),
                            "context": dict(context or {})}
    if fhir_server:
        body["fhirServer"] = str(fhir_server)
    if prefetch:
        body["prefetch"] = dict(prefetch)
    return _http("POST", base.rstrip("/") + "/cds-services/" + quote(service_id),
                 headers={"Accept": "application/json",
                          "Content-Type": "application/json"}, json_body=body,
                 require_write=True)


# --------------------------------------------------------------------------- #
# #565 HL7 v2 parser (real, offline) + HAPI builder
# --------------------------------------------------------------------------- #
def hl7v2_parse(message: str) -> dict[str, Any]:
    """Parse an HL7 v2 pipe-delimited message into segments/fields."""
    text = str(message or "").replace("\r\n", "\r").replace("\n", "\r").strip("\r")
    if not text:
        return {"ok": False, "error": "message is required"}
    raw_segments = [s for s in text.split("\r") if s.strip()]
    if not raw_segments or not raw_segments[0].startswith("MSH"):
        return {"ok": False, "error": "HL7 message must start with MSH segment"}
    segments: list[dict[str, Any]] = []
    for raw in raw_segments:
        parts = raw.split("|")
        seg_name = parts[0]
        # MSH: MSH-1 is the field separator itself; MSH-2 is parts[1]...
        fields = parts[1:]
        segments.append({"name": seg_name, "fields": fields})
    msh = segments[0]["fields"]
    encoding_chars = msh[0] if msh else "^~\\&"
    comp_sep = encoding_chars[0] if encoding_chars else "^"
    message_type = msh[7] if len(msh) > 7 else ""
    control_id = msh[8] if len(msh) > 8 else ""
    msh9 = msh[9] if len(msh) > 9 else ""

    def _comp(field: str, index: int = 0) -> str:
        parts = str(field or "").split(comp_sep)
        return parts[index] if len(parts) > index else ""

    patient = {}
    for seg in segments:
        if seg["name"] == "PID":
            f = seg["fields"]
            patient = {
                "patient_id": _comp(f[2], 0) if len(f) > 2 else "",
                "patient_name": _comp(f[4], 0).replace("^", " ") if len(f) > 4 else "",
                "birth_date": f[6] if len(f) > 6 else "",
                "sex": f[7] if len(f) > 7 else "",
            }
            break
    events = []
    for seg in segments:
        if seg["name"] == "OBX":
            f = seg["fields"]
            events.append({"identifier": _comp(f[2], 0) if len(f) > 2 else "",
                           "value": f[4] if len(f) > 4 else "",
                           "units": _comp(f[5], 0) if len(f) > 5 else ""})
    return {"ok": True, "message_type": message_type, "control_id": control_id,
            "encoding_chars": encoding_chars, "segment_names": [s["name"] for s in segments],
            "patient": patient, "observations": events}


def hapi_hl7v2_build_request(path: str = "/hl7v2", params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """HAPI FHIR server HL7 v2 endpoint builder (configure HAPI_HL7V2_URL)."""
    base = (os.getenv("HAPI_HL7V2_URL") or "").strip()
    return _builder("hapi_hl7v2", base, path, params)


# --------------------------------------------------------------------------- #
# #556 Orthanc / #566 Mirth
# --------------------------------------------------------------------------- #
def orthanc_build_request(path: str = "/system", params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    base = (os.getenv("ORTHANC_URL") or "").strip()
    user = (os.getenv("ORTHANC_USER") or "orthanc").strip()
    password = os.getenv("ORTHANC_PASSWORD") or ""
    auth = (user, password) if os.getenv("ORTHANC_PASSWORD") else None
    return _builder("orthanc", base, path, params, auth=auth)


def orthanc_system() -> dict[str, Any]:
    built = orthanc_build_request("/system")
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"], auth=built["auth"])


def orthanc_list_patients(limit: int = 20) -> dict[str, Any]:
    built = orthanc_build_request("/patients", {"limit": int(limit or 20)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"], auth=built["auth"])


def mirth_build_request(path: str = "/api/channels", params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    base = (os.getenv("MIRTH_URL") or "").strip()
    user = (os.getenv("MIRTH_USERNAME") or "").strip()
    password = os.getenv("MIRTH_PASSWORD") or ""
    headers = {"X-Requested-With": "OKTIMAS", "Accept": "application/json"}
    auth = (user, password) if user else None
    return _builder("mirth", base, path, params, headers=headers, auth=auth)


def mirth_list_channels() -> dict[str, Any]:
    built = mirth_build_request("/api/channels")
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"], auth=built["auth"])


# --------------------------------------------------------------------------- #
# #555 pynetdicom C-ECHO
# --------------------------------------------------------------------------- #
def dicom_echo(host: str, port: int = 11112, called_ae: str = "ANY-SCP",
               calling_ae: str = "OKTIMAS", timeout: int = 10,
               allow_network: bool = False) -> dict[str, Any]:
    """DICOM C-ECHO verification using pynetdicom (network gated)."""
    host = str(host or "").strip()
    if not host:
        return {"ok": False, "error": "host is required"}
    if not allow_network and os.getenv("HEALTH_ALLOW_NETWORK") != "1":
        return {"ok": False, "network": True,
                "error": "network access refused: set HEALTH_ALLOW_NETWORK=1 or allow_network=True"}
    gate = _gate()
    if not gate.get("ok"):
        return gate
    try:
        from pynetdicom import AE, VerificationPresentationContexts  # type: ignore

        ae = AE(ae_title=str(calling_ae or "OKTIMAS"))
        for cx in VerificationPresentationContexts:
            ae.add_requested_context(cx.abstract_syntax)
        assoc = ae.associate(host, int(port), ae_title=str(called_ae or "ANY-SCP"),
                             timeout=int(timeout or 10))
        if not assoc.is_established:
            return {"ok": False, "error": "association failed (server unreachable or AE title mismatch)"}
        try:
            status = assoc.send_c_echo()
        finally:
            assoc.release()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    is_ok = bool(status and getattr(status, "Status", None) == 0x0000)
    return {"ok": is_ok, "env": gate["env"], "status": str(status), "host": host, "port": int(port)}


# --------------------------------------------------------------------------- #
# #561/#562 SimpleITK image info (ITK real reader)
# --------------------------------------------------------------------------- #
def sitk_available() -> bool:
    try:
        import SimpleITK  # type: ignore  # noqa: F401
        return True
    except Exception:
        return False


def sitk_image_info(path: str) -> dict[str, Any]:
    """Read image metadata via SimpleITK (ITK)."""
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not os.path.isfile(path):
        return {"ok": False, "error": "file not found"}
    try:
        import SimpleITK as sitk  # type: ignore

        image = sitk.ReadImage(path)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    info: dict[str, Any] = {"ok": True, "path": path,
                            "dimension": image.GetDimension(),
                            "size": list(image.GetSize()),
                            "spacing": list(image.GetSpacing()),
                            "origin": list(image.GetOrigin()),
                            "pixel_id": image.GetPixelIDTypeAsString()}
    try:
        stats = sitk.StatisticsImageFilter()
        stats.Execute(image)
        info["min"] = stats.GetMinimum()
        info["max"] = stats.GetMaximum()
        info["mean"] = stats.GetMean()
    except Exception:
        pass
    return info


# --------------------------------------------------------------------------- #
# #567 Snowstorm SNOMED CT
# --------------------------------------------------------------------------- #
def _snowstorm_base() -> str:
    return (os.getenv("SNOWSTORM_URL") or "https://snowstorm.ihtsdotools.org/snowstorm/snomed-ct").rstrip("/")


def snowstorm_build_request(path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    gate = _gate()
    if not gate.get("ok"):
        return gate
    p = str(path or "").strip()
    if p and not p.startswith("/"):
        p = "/" + p
    url = _snowstorm_base() + p
    clean = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if clean:
        url += ("&" if "?" in url else "?") + urlencode(clean)
    return {"ok": True, "url": url, "headers": {"Accept": "application/json"}}


def snowstorm_search(term: str, limit: int = 10, branch: str = "MAIN") -> dict[str, Any]:
    term = str(term or "").strip()
    if not term:
        return {"ok": False, "error": "term is required"}
    built = snowstorm_build_request(f"/browser/{quote(branch)}/concepts",
                                    {"term": term, "limit": int(limit or 10)})
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


def snowstorm_get_concept(concept_id: str, branch: str = "MAIN") -> dict[str, Any]:
    concept_id = str(concept_id or "").strip()
    if not concept_id:
        return {"ok": False, "error": "concept_id is required"}
    built = snowstorm_build_request(f"/browser/{quote(branch)}/concepts/{quote(concept_id)}")
    if not built.get("ok"):
        return built
    return _http("GET", built["url"], headers=built["headers"])


# --------------------------------------------------------------------------- #
# #568 UMLS / #569 RxNorm / #570 LOINC / #571 openFDA / #572 ClinicalTrials
# --------------------------------------------------------------------------- #
def umls_search(term: str, page_size: int = 10, search_type: str = "words") -> dict[str, Any]:
    term = str(term or "").strip()
    if not term:
        return {"ok": False, "error": "term is required"}
    key = (os.getenv("UMLS_API_KEY") or "").strip()
    if not key:
        return {"ok": False, "error": "missing credentials: set UMLS_API_KEY"}
    gate = _gate()
    if not gate.get("ok"):
        return gate
    return _http("GET", "https://uts-ws.nlm.nih.gov/rest/search/current", params={
        "string": term, "apiKey": key, "pageSize": int(page_size or 10),
        "searchType": str(search_type or "words")})


def rxnorm_drugs(name: str, limit: int = 10) -> dict[str, Any]:
    name = str(name or "").strip()
    if not name:
        return {"ok": False, "error": "name is required"}
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("RXNORM_URL") or "https://rxnav.nlm.nih.gov/REST").rstrip("/")
    return _http("GET", base + "/drugs.json", params={"name": name, "maxEntries": int(limit or 10)})


def loinc_search(terms: str, max_list: int = 10) -> dict[str, Any]:
    terms = str(terms or "").strip()
    if not terms:
        return {"ok": False, "error": "terms is required"}
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("LOINC_URL") or "https://clinicaltables.nlm.nih.gov/api/loinc_items/v3").rstrip("/")
    return _http("GET", base + "/search", params={
        "terms": terms, "maxList": int(max_list or 10),
        "df": "LOINC_NUM,LONG_COMMON_NAME,SHORTNAME"})


def openfda_search(endpoint: str = "drug/event", search: str = "",
                   limit: int = 5) -> dict[str, Any]:
    endpoint = str(endpoint or "drug/event").strip().strip("/")
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("OPENFDA_URL") or "https://api.fda.gov").rstrip("/")
    params: dict[str, Any] = {"limit": int(limit or 5)}
    if search:
        params["search"] = str(search)
    return _http("GET", f"{base}/{endpoint}.json", params=params)


def clinicaltrials_search(term: str, page_size: int = 5) -> dict[str, Any]:
    term = str(term or "").strip()
    if not term:
        return {"ok": False, "error": "term is required"}
    gate = _gate()
    if not gate.get("ok"):
        return gate
    base = (os.getenv("CLINICALTRIALS_URL") or "https://clinicaltrials.gov/api/v2").rstrip("/")
    return _http("GET", base + "/studies", params={
        "query.term": term, "pageSize": int(page_size or 5),
        "format": "json"})


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def health_apis_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS health / clinical / DICOM APIs",
        "rows": {
            "543": "GNU Health (REST builder)", "544": "HospitalRun (REST builder)",
            "545": "Bahmni / OpenMRS (REST)", "546": "VistA (RPC builder)",
            "550": "Firely .NET (note; FHIR covered by fhir_integration)",
            "552": "CDS Hooks (discovery + invoke)", "553": "OpenCDS (SOAP builder)",
            "555": "pynetdicom (C-ECHO, network-gated)", "556": "Orthanc (REST)",
            "557–562": "DICOM libs/tools — SimpleITK real reader; dcm4che/GDCM/DCMTK/MITK CLI notes",
            "565": "HAPI HL7 v2 (HL7 v2 parser + builder)", "566": "Mirth Connect (REST)",
            "567": "Snowstorm SNOMED CT", "568": "UMLS", "569": "RxNorm",
            "570": "LOINC (NLM Clinical Tables)", "571": "openFDA",
            "572": "ClinicalTrials.gov API v2",
        },
        "available": is_health_apis_available(),
        "pynetdicom_available": _has("pynetdicom"),
        "simpleitk_available": sitk_available(),
        "default_env": "sandbox",
        "live_gate": "HEALTH_ENV=production + HEALTH_ALLOW_LIVE=1 (Tier 3 — PHI)",
        "write_gate": "HEALTH_ALLOW_WRITE=1",
        "network_gate": "HEALTH_ALLOW_NETWORK=1 or allow_network=True (DICOM C-ECHO)",
        "capabilities": [
            "is_health_apis_available", "health_config_summary",
            "gnuhealth_build_request", "hospitalrun_build_request",
            "bahmni_build_request", "openmrs_list_patients", "vista_build_request",
            "opencds_build_request", "cds_hooks_discovery", "cds_hooks_invoke",
            "hl7v2_parse", "hapi_hl7v2_build_request",
            "orthanc_build_request", "orthanc_system", "orthanc_list_patients",
            "mirth_build_request", "mirth_list_channels",
            "dicom_echo", "sitk_available", "sitk_image_info",
            "snowstorm_build_request", "snowstorm_search", "snowstorm_get_concept",
            "umls_search", "rxnorm_drugs", "loinc_search", "openfda_search",
            "clinicaltrials_search",
        ],
    }


def _has(module: str) -> bool:
    try:
        import importlib.util as u
        return bool(u.find_spec(module))
    except Exception:
        return False


__all__ = [
    "is_health_apis_available", "health_config_summary", "health_apis_get_info",
    "gnuhealth_build_request", "hospitalrun_build_request", "bahmni_build_request",
    "openmrs_list_patients", "vista_build_request", "opencds_build_request",
    "cds_hooks_discovery", "cds_hooks_invoke", "hl7v2_parse", "hapi_hl7v2_build_request",
    "orthanc_build_request", "orthanc_system", "orthanc_list_patients",
    "mirth_build_request", "mirth_list_channels",
    "dicom_echo", "sitk_available", "sitk_image_info",
    "snowstorm_build_request", "snowstorm_search", "snowstorm_get_concept",
    "umls_search", "rxnorm_drugs", "loinc_search", "openfda_search",
    "clinicaltrials_search",
]
