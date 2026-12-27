# Real Integration — SOC / DFIR / AppSec Platforms Wave (#387–#463 subset)

**Date:** 2026-12-23 · **Status:** ✅ clean-room REST clients + offline Elastic rules parser, tests green (14/14)
**Module:** `brain/soc_dfir_platforms_integration.py` · **Tests:** `tests/test_soc_dfir_platforms_real.py`

---

## 1. Covered rows

| Row | Platform | Binding |
|---|---|---|
| 388 | Velociraptor | REST builder (`{base}/api/v1/GetClients`) |
| 389 | GRR | REST builder (Bearer) |
| 391 | Wazuh | JWT auth (`GET /security/user/authenticate` Basic) + `/agents` |
| 392 | Security Onion | REST builder (Bearer) |
| 400 | Cuckoo | REST builder (`{base}/api/v1/tasks/`) |
| 406 | Timesketch | REST `GET /api/v1/sketches/` (Bearer) |
| 407 | Cortex | REST builder (Bearer) |
| 408 | SpiderFoot | REST builder (Bearer `SPIDERFOOT_API_KEY`) |
| 421 | DefectDojo | REST `GET /api/v2/findings/` + `/products/` (`Token` auth) |
| 422 | Faraday | REST builder (Bearer) |
| 432 | FOSSology | REST builder (Bearer) |
| 463 | Elastic detection rules | **offline YAML rules parser** — `rule_id`, `name`, `query`, `language` (eql/kuery/lucene/esql), `severity`, directory analyzer with severity histogram |

Not covered in this wave: #387 DFIR ORC (CLI), #400 Auto/real sandbox submit, #401 Autopsy, #404 Rekall,
#411 recon-ng, #414 GHunt, #415 WhatsMyName — CLI/GUI/non-API tools; documented honestly.

## 2. Safety

- Sandbox default (`SOCPLAT_ENV`); production `SOCPLAT_ENV=production` + `SOCPLAT_ALLOW_LIVE=1` (Tier 3).
- Write calls require `SOCPLAT_ALLOW_WRITE=1`; builders enforce gates.
- Secrets only from env; never logged. Tests offline: builders, YAML parser, gates, guards.

## 3. Verification

```
python -m unittest discover -s tests -p "test_soc_dfir_platforms_real.py" -v
-> Ran 14 tests ... OK
```

## 4. Limits (honest)

1. Live calls ke liye each platform URL + token chahiye (is env mein nahi).
2. Velociraptor auth `api.config.yaml` gRPC/http gateway se hota hai — builder URL/params deta hai.
3. Elastic rules parser structural checks karta hai (full detection-rule JSON schema validation nahi).
4. Security Onion/Cuckoo API paths version-specific ho sakte hain — caller adjust kare.
