# Real Integration #375–#376 — GS1 EPCIS 2.0

**Date:** 2026-12-19 · **Status:** ✅ clean-room validator/builder + epcpy (MIT), tests green
**Facts:** GS1 EPCIS 2.0 public JSON schema (verified 2026-12-19)
**Repo note:** `gs1/epcis` / `gs1/EPCIS` par licence **NOASSERTION** — koi file copy nahi ki.

---

## 1. Sach / reality check

- GS1 EPCIS 2.0 JSON schema (public): event `type` ∈ {ObjectEvent,
  AggregationEvent, TransactionEvent, TransformationEvent, AssociationEvent};
  common fields `eventTime`, `recordTime`, `eventID` (URI), `action` ∈
  {OBSERVE, ADD, DELETE}; document: `type: EPCISDocument`, `schemaVersion`,
  `creationDate`, `epcisBody.eventList`.
- GS1 repos `gs1/epcis` & `gs1/EPCIS` par **license NOASSERTION** → inki files
  copy nahi kin; schema facts se clean-room validator/builder banaya.
- Identifiers ke liye MIT **`epcpy==0.1.8`** (PyPI; SGTIN → GS1 key verified:
  `urn:epc:id:sgtin:0614141.107346.2017` → `10614141073464`).

## 2. Files

| File | Role |
|---|---|
| `brain/gs1_epcis_integration.py` | validator + builder + epcpy parse (8 functions) |
| `brain/tool_registry.py` | 7 tools: `gs1_epcis_status`, `gs1_parse_epc`, `gs1_epc_scheme`, `epcis2_validate_event`, `epcis2_validate_document`, `epcis2_build_event`, `epcis2_build_document` |
| `tests/test_gs1_epcis_real.py` | 10 offline tests |
| `requirements.txt` | `epcpy==0.1.8` |
| `docs/REAL_INTEGRATION_375_376_GS1_EPCIS.md` | ye doc |

## 3. Safety / limits (honest)

- Pure offline validation/construction — koi network, koi publishing.
- Validator **structural** hai (full GS1 JSON-Schema draft-07 validation nahi).
- `epcpy` missing ho to identifier helpers clean no-op; event validator always works.

## 4. Verification

```
python -m unittest discover -s tests -p "test_gs1_epcis_real.py" -v
-> Ran 10 tests ... OK (0.2s)
```
