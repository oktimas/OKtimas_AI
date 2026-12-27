# Real Integration #356 — Yodlee (Core API v1.1)

**Date:** 2026-12-10 · **Status:** ✅ real binding, tests green
**Official artefact:** https://github.com/yodlee/OpenAPI · **License:** MIT
**Spec:** Swagger 2.0 — 70 paths / 267 definitions
**Local copy:** `external_clones/yodlee__OpenAPI/` (+ JSON cache)

---

## 1. Sach / reality check

Row #356 `yodlee/*` org hai (5 repos). Sab MIT. Sab se qeemti:
`yodlee/OpenAPI` — poora Core APIs spec. Koi official Python SDK nahi.

Is liye integration do layers mein:

1. **Spec layer** — official Swagger se endpoints/schemas + offline validation.
2. **Native client** — Yodlee Core API v1.1 (httpx), sandbox default:
   - `POST /auth/token` (form: `clientId`, `secret`, optional `loginName`)
   - `GET /user`, `/accounts`, `/transactions`, `/holdings`, `/providers`
   - har call par `Api-Version: 1.1` + `Authorization: Bearer <token>`

## 2. Files

| File | Role |
|---|---|
| `brain/yodlee_integration.py` | spec loader/validator + native client (14 functions) |
| `brain/tool_registry.py` | 13 `yodlee_*` tools (lazy) |
| `tests/test_yodlee_real.py` | 9 offline tests |
| `external_clones/yodlee__OpenAPI/` | MIT spec copy + JSON cache |
| `docs/REAL_INTEGRATION_356_YODLEE.md` | ye doc |

## 3. Capabilities

| Tool | Kaam |
|---|---|
| `yodlee_status` / `yodlee_config_summary` | self-check, secret-free config |
| `yodlee_spec_summary` / `yodlee_endpoints` / `yodlee_schema` / `yodlee_validate` | spec layer |
| `yodlee_auth_token` | `/auth/token` client credentials |
| `yodlee_api_get` | generic documented GET |
| `yodlee_get_user` / `yodlee_get_accounts` / `yodlee_get_transactions` / `yodlee_get_holdings` / `yodlee_get_providers` | read helpers |

## 4. Safety

- **Sandbox default:** `YODLEE_ENV` unset → `https://sandbox.api.yodlee.com/ysl`.
- **Production double gate:** `YODLEE_ENV=production` + `YODLEE_ALLOW_LIVE=1`.
- **Read-only:** is module mein koi account-mutating endpoint nahi.
- Secrets env se: `YODLEE_CLIENT_ID`, `YODLEE_SECRET`; kabhi log/return nahi.
- Tests offline; base URL `YODLEE_BASE_URL` se override ho sakta hai.

## 5. Verification

```
python -m unittest discover -s tests -p "test_yodlee_real.py" -v
-> Ran 9 tests ... OK (9.5s)
```

## 6. Limits (honest)

1. Live calls ke liye Yodlee clientId/secret chahiye — is env mein nahi.
2. Base URLs Yodlee docs se hain (spec mein host nahi tha); `YODLEE_BASE_URL`
   se override kar sakte hain.
3. Write/mutation endpoints (manual accounts, consents, payments) intentionally
   included nahi — unke liye alag Tier 3 review chahiye.
