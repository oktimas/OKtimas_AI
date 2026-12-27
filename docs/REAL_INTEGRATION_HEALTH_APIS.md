# Real Integration — Health / Clinical / DICOM Wave (#543–#572 subset)

**Date:** 2026-12-23 · **Status:** ✅ clean-room REST + real HL7/SIMPLEITK/PYNETDICOM bindings, tests green (16/16)
**Module:** `brain/health_apis_integration.py` · **Tests:** `tests/test_health_apis_real.py`

---

## 1. Covered rows

| Rows | Platform | Binding |
|---|---|---|
| 552 | CDS Hooks | spec REST: `GET /cds-services` (discovery), `POST /cds-services/{id}` (invoke, write-gated) |
| 555 | pynetdicom | **real DICOM C-ECHO** via `pynetdicom 3.0.4` (network gate `HEALTH_ALLOW_NETWORK=1`) |
| 556 | Orthanc | REST `/system`, `/patients` (Basic auth) |
| 561–562 | ITK / SimpleITK | **SimpleITK 2.6.0** real image reader (dimension/size/spacing/origin/pixel type/stats) |
| 565 | HAPI HL7 v2 | **real HL7 v2 pipe parser** (MSH/PID/OBX, encoding chars, observations) + HAPI builder |
| 566 | Mirth Connect | REST `/api/channels` (Basic + X-Requested-With) |
| 567 | Snowstorm SNOMED CT | REST `/browser/{branch}/concepts` (search/get) |
| 568 | UMLS | REST `uts-ws.nlm.nih.gov/rest/search/current` (`UMLS_API_KEY`) |
| 569 | RxNorm | REST `rxnav.nlm.nih.gov/REST/drugs.json` |
| 570 | LOINC | NLM Clinical Tables `clinicaltables.nlm.nih.gov/api/loinc_items/v3/search` |
| 571 | openFDA | REST `api.fda.gov/{endpoint}.json` |
| 572 | ClinicalTrials.gov | REST `clinicaltrials.gov/api/v2/studies` |
| 543–546 | GNU Health · HospitalRun · Bahmni/OpenMRS · VistA | REST/RPC builders + `openmrs_list_patients` |
| 553 | OpenCDS | SOAP builder note |

Not covered: #557 dcm4che, #558 GDCM, #559 DCMTK, #560 MITK (C++/Java CLI tools; SimpleITK covers the
ITK library path), #550 Firely .NET (FHIR servers covered by `fhir_integration.py`).

## 2. Safety

- Sandbox default (`HEALTH_ENV`); production `HEALTH_ENV=production` + `HEALTH_ALLOW_LIVE=1` (Tier 3 — PHI).
- Writes require `HEALTH_ALLOW_WRITE=1` (CDS invoke); DICOM network needs `HEALTH_ALLOW_NETWORK=1`.
- Secrets env se only; PHI payloads never logged.

## 3. Verification

```
python -m unittest discover -s tests -p "test_health_apis_real.py" -v
-> Ran 16 tests ... OK
```

Covers: HL7 v2 parse (ADT^A01/PID/OBX), SimpleITK real image write→read stats, Orthanc/Mirth/OpenMRS/
Snowstorm/other builders, CDS hooks gates, DICOM network gate, production gate, guards.

## 4. Limits (honest)

1. Live calls ke liye platform URLs/keys (UMLS key etc.) chahiye — is env mein nahi.
2. DICOM C-ECHO network par test nahi (gate + library presence verified).
3. HL7 v2 parser common segments (MSH/PID/OBX) cover karta hai; full v2.x schema validation nahi.
4. Public APIs (Snowstorm/RxNorm/LOINC/openFDA/ClinicalTrials) ke live calls internet par depend karte hain.
