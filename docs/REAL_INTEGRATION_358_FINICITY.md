# Real Integration #358 — Finicity / Mastercard Open Banking (US)

**Date:** 2026-12-18 · **Status:** ✅ real binding, tests green
**Official artefact:** https://github.com/Mastercard/open-banking-us-openapi
**License:** Apache-2.0 (verified)
**Spec:** OpenAPI 3.0.3 — 139 paths / 802 schemas · **Server:** `https://api.finicity.com`
**Local copy:** `external_clones/mastercard__open-banking-us-openapi/` (+ JSON cache)

---

## 1. Sach / reality check

Row #358 `finicity/*` org GitHub par sirf `we-moved` rakhta hai — Finicity
Mastercard ka hissa ban gaya hai. Mastercard org mein official
**`open-banking-us-openapi`** (Apache-2.0) mila: US Open Banking (Finicity) ki
poori OpenAPI spec. Koi official Python SDK nahi.

Integration = spec layer + native REST client:

- Auth: `POST /aggregation/v2/partners/authentication`
  body `{partnerId, partnerSecret}`, header `Finicity-App-Key` → `{token}`
  (~2h; module 90 min par refresh karta hai, memory-cached)
- Har call: `Finicity-App-Key` + `Finicity-App-Token`
- Read helpers: active customers, customer accounts, account, transactions (v3)
- Connect: `POST /connect/v2/generate` (write gate)

## 2. Files

| File | Role |
|---|---|
| `brain/finicity_integration.py` | spec loader/validator + native client (16 functions) |
| `brain/tool_registry.py` | 15 `finicity_*` tools (lazy) |
| `tests/test_finicity_real.py` | 9 offline tests |
| `external_clones/mastercard__open-banking-us-openapi/` | Apache-2.0 spec copy + JSON cache |
| `docs/REAL_INTEGRATION_358_FINICITY.md` | ye doc |

## 3. Capabilities

| Tool | Kaam |
|---|---|
| `finicity_status` / `finicity_config_summary` | self-check, secret-free config |
| `finicity_spec_summary` / `finicity_endpoints` / `finicity_schema` / `finicity_validate` | spec layer |
| `finicity_auth_token` / `finicity_clear_token_cache` | partner auth |
| `finicity_api_get` / `finicity_api_post` | documented endpoints (write-gated) |
| `finicity_list_active_customers` | `/aggregation/v2/customers/active` |
| `finicity_get_customer_accounts` / `finicity_get_account` | customer accounts |
| `finicity_get_customer_transactions` | `/aggregation/v3/customers/{id}/transactions` |
| `finicity_generate_connect_link` | `/connect/v2/generate` (write gate) |

## 4. Safety

- **Sandbox default:** `FINICITY_ENV` unset → `sandbox` (same host, test partner keys).
- **Production gate:** `FINICITY_ENV=production` + `FINICITY_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `FINICITY_ALLOW_WRITE=1` (POST/Connect link).
- Secrets env se: `FINICITY_PARTNER_ID`, `FINICITY_PARTNER_SECRET`,
  `FINICITY_APP_KEY`; never logged.
- Offline tests: spec + guards + validation only.

## 5. Verification

```
python -m unittest discover -s tests -p "test_finicity_real.py" -v
-> Ran 9 tests ... OK (12.2s)
```

## 6. Limits (honest)

1. Live calls ke liye Finicity partner credentials chahiye — is env mein nahi.
2. Transactions params spec `$ref` hain; helper `params` dict leta hai (guess
   nahi kiya). Exact param names spec se resolve kiye ja sakte hain.
3. Connect flow ka browser-side experience (Connect Web SDK) alag repo hai;
   yahan sirf URL generation + API calls integrate hui hain.
