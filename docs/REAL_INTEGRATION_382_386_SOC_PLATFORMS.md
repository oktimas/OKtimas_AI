# Real Integration #382–#386 — SOC Platforms (MISP · OpenCTI · Yeti · TheHive · Shuffle)

**Date:** 2026-12-19 · **Status:** ✅ clean-room native REST/GraphQL clients, tests green
**Module:** `brain/soc_platforms_integration.py` · **Tests:** `tests/test_soc_platforms_real.py`

---

## 1. Sach / reality check

Pichhli wave ka `brain/wave_repos_381_400.py` sirf **spec scaffold** tha ("native
adapter ... spec scaffold"). Ab har platform ke liye **asli HTTP client** hai:

| Platform | Repo / Licence | Auth | Key endpoints |
|---|---|---|---|
| MISP (#382) | MISP/MISP · AGPL-3.0 | `Authorization: <api key>` | GET `/servers/getVersion`, POST `/attributes/restSearch`, POST `/events/restSearch`, GET `/events/view/{id}`, POST `/events/add` |
| OpenCTI (#383) | OpenCTI-Platform/opencti · GPL-3.0 | `Bearer` | POST `/graphql` (`me`, generic `opencti_graphql`) |
| Yeti (#384) | yeti-platform/yeti · Apache-2.0 | `Bearer` + `X-API-KEY` (dual) | GET `/api/observables`, `/api/entities`, `/api/tasks` |
| TheHive (#385) | TheHive-Project/TheHive · AGPL-3.0 | `Bearer` | GET `/api/v1/status`, `/api/v1/alert`, `/api/v1/case`; POST `/api/v1/alert` |
| Shuffle (#386) | Shuffle/Shuffle · AGPL-3.0 | `Bearer` | GET `/api/v1/workflows`, GET `/api/v1/workflows/{id}`, POST `/api/v1/workflows/{id}/run` |

Koi upstream code copy nahi (AGPL/GPL safe) — clean-room clients.

## 2. Files

| File | Role |
|---|---|
| `brain/soc_platforms_integration.py` | 5 platform clients + pure request builder (20 functions) |
| `brain/tool_registry.py` | 20 tools (`soc_*`, `misp_*`, `opencti_*`, `yeti_*`, `thehive_*`, `shuffle_*`) |
| `tests/test_soc_platforms_real.py` | 11 offline tests |
| `docs/REAL_INTEGRATION_382_386_SOC_PLATFORMS.md` | ye doc |

Purane scaffold tools (`misp`, `opencti`, `yeti`, `thehive`, `shuffle`) chhede
nahi gaye — naye tools distinct names se hain (no breaking changes).

## 3. Safety

- **Sandbox default:** `SOC_ENV` unset → `sandbox`.
- **Production gate:** `SOC_ENV=production` + `SOC_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `SOC_ALLOW_WRITE=1` (MISP add event, TheHive create alert, Shuffle run workflow).
- Keys env se only: `MISP_URL`/`MISP_API_KEY`, `OPENCTI_URL`/`OPENCTI_API_KEY`,
  `YETI_URL`/`YETI_API_KEY`, `THEHIVE_URL`/`THEHIVE_API_KEY`,
  `SHUFFLE_URL`/`SHUFFLE_API_KEY`; never logged.

## 4. Verification

```
python -m unittest discover -s tests -p "test_soc_platforms_real.py" -v
-> Ran 11 tests ... OK (4.1s)
```

Covers: pure request builder per platform (URL, headers, body, params encoding),
credential / production / write gates, input guards. Network calls tested nahi
(live instances/keys is env mein nahi).

## 5. Limits (honest)

1. Live calls ke liye platform URL + API key chahiye — is env mein nahi.
2. Endpoint paths/variants public docs par based hain; version differences possible
   (e.g. TheHive v5 alert/case endpoints, Shuffle auth variants).
3. GraphQL queries caller-supplied hain (OpenCTI schema-version specific); `me` query
   standard hai.
