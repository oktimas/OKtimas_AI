# Real Integration #377 — OpenSanctions

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Repo:** https://github.com/opensanctions/opensanctions (MIT code)
**API:** `https://api.opensanctions.org` (yente) · **Data:** CC BY-NC 4.0 (non-commercial)

---

## 1. Sach / reality check

- API **API key maangti hai** (bina key `401 Unauthorized` verify hua).
- Public data index (no key): `https://data.opensanctions.org/datasets/latest/index.json`
  — **523 datasets** (verified 2026-12-19).
- **LICENCE WARNING:** code MIT hai, lekin **data CC BY-NC 4.0 (non-commercial)** hai.
  Commercial use ke liye OpenSanctions se licence chahiye — docs mein clear note.

Endpoints (yente):
- `GET /search/{dataset}?q=...&limit=...&schema=...&fuzzy=true`
- `POST /match/{dataset}` body `{"queries": {...}}`
- `GET /entities/{entity_id}?dataset=...`
- Auth: `Authorization: ApiKey <key>`

## 2. Files

| File | Role |
|---|---|
| `brain/opensanctions_integration.py` | native API client + data index + offline screening (8 functions) |
| `brain/tool_registry.py` | 7 `opensanctions_*` tools (lazy) |
| `tests/test_opensanctions_real.py` | 7 offline tests |
| `docs/REAL_INTEGRATION_377_OPENSANCTIONS.md` | ye doc |

## 3. Capabilities

| Tool | Kaam |
|---|---|
| `opensanctions_status` / `opensanctions_config_summary` | self-check |
| `opensanctions_search` | API search |
| `opensanctions_match` | API match (queries mapping) |
| `opensanctions_get_entity` | entity by id |
| `opensanctions_datasets` | public data index catalog (no key) |
| `opensanctions_screen` | **offline** name screening (Jaccard tokens, threshold) |

## 4. Safety

- **Sandbox default:** `OPENSANCTIONS_ENV` unset → `sandbox`.
- **Production gate:** `OPENSANCTIONS_ENV=production` + `OPENSANCTIONS_ALLOW_LIVE=1`.
- API key env se: `OPENSANCTIONS_API_KEY`; never logged.
- Tests offline (screening + guards only).

## 5. Verification

```
python -m unittest discover -s tests -p "test_opensanctions_real.py" -v
-> Ran 7 tests ... OK (0.7s)
```

## 6. Limits (honest)

1. Live search/match ke liye OpenSanctions API key chahiye (is env mein nahi).
2. Data CC BY-NC 4.0 — commercial product mein use se pehle licence lena zaroori.
3. Offline `opensanctions_screen` simple token-overlap hai (production-grade
   entity resolution ke liye API /match ya local yente use karein).
