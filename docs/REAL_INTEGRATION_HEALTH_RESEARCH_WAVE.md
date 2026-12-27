# Real Integration — Health + Research Wave (#541–#551 FHIR · #554 DICOM · #573–#578 Research APIs)

**Date:** 2026-12-21 · **Status:** ✅ real bindings, tests green

---

## 1. #541–#551 FHIR R4 — `brain/fhir_integration.py`

Two layers:
1. **Validation** — official **`fhir.resources` 8.4.0** models (`model_validate`):
   Patient, Observation, Condition, Encounter, MedicationRequest, Practitioner,
   Organization, DiagnosticReport, AllergyIntolerance, Procedure, Immunization, …
2. **REST client** (clean-room httpx) for HAPI FHIR / Microsoft FHIR Server /
   OpenEMR / OpenMRS FHIR endpoints:
   - `GET /metadata` (CapabilityStatement), `GET /{Type}?params` (search),
     `GET /{Type}/{id}` (read), `POST /{Type}` (create — write gate)
   - `Authorization: Bearer <token>` optional; `Accept: application/fhir+json`
   - **PHI safety:** `FHIR_ENV=production` + `FHIR_ALLOW_LIVE=1` (Tier 3), writes `FHIR_ALLOW_WRITE=1`.
- Tools: `fhir_status`, `fhir_config_summary`, `fhir_validate_resource`,
  `fhir_build_request`, `fhir_get_metadata`, `fhir_search`, `fhir_read`,
  `fhir_create`, `fhir_patient_search`, `fhir_observation_search`.
- Tests: `tests/test_fhir_real.py` → **10/10 OK** (valid Patient/Observation,
  invalid birthDate rejected, builder URL/headers, gates).

## 2. #554 pydicom — `brain/pydicom_integration.py`

Official **`pydicom` 3.0.2** (MIT) — real DICOM handling:
- `dicom_read_metadata(path)` — patient/modality/UIDs/rows/cols/transfer syntax
- `dicom_list_tags(path, limit)` — data elements (tag, keyword, VR, value)
- `dicom_validate(path)` — required UIDs + file_meta checks
- `dicom_anonymize(path, output_path, overwrite=False, keep_study_uid=False)` —
  PHI tags remove + new SOP/Study/Series UIDs; naya file likhta hai (overwrite flag ke bina purani file nahi chhedta)
- Backward-compatible: `is_pydicom_available`, `pydicom_memory_add`, `pydicom_memory_search`, `pydicom_get_info`.
- Tests: `tests/test_pydicom_real.py` → **6/6 OK** (pydicom se generated real DICOM file par read/list/validate/anonymize).

## 3. #573–#578 Research metadata APIs — `brain/research_apis_integration.py`

Clean-room native clients (read-only GET):
| API | Base | Auth |
|---|---|---|
| OpenAlex (#573) | `api.openalex.org` | none (+ polite `mailto`) |
| Crossref (#574) | `api.crossref.org` | none (+ polite `mailto`) |
| DataCite (#575) | `api.datacite.org` | none |
| ORCID (#576) | `pub.orcid.org/v3.0` | optional token |
| Unpaywall (#577) | `api.unpaywall.org/v2` | `UNPAYWALL_EMAIL` required |
| CORE (#578) | `api.core.ac.uk/v3` | `CORE_API_KEY` bearer |

Functions: `research_build_request`, `openalex_search_works/get_work`,
`crossref_search_works/get_work`, `datacite_search_dois/get_doi`,
`orcid_get_works/search`, `unpaywall_get_doi`, `core_search_works`.
Tests: `tests/test_research_apis_real.py` → **8/8 OK** (builders, gates, guards).

## 4. Limits (honest)

1. Live calls ke liye base URL/token/email/key chahiye (is env mein nahi) — tests offline hain.
2. FHIR REST client generic hai; resource-specific search params caller deta hai.
3. DICOM anonymize PS3.15 profile ka subset hai (listed PHI tags); full HIPAA/GDPR
   profile (UID remapping mapping table, pixel burn-in cleanup) nahi.
4. Research APIs public endpoints hain — rate limits/polite pool caller manage kare.
