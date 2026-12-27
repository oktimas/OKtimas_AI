# Real Integration #355 — Tink (Open Banking AIS/PIS)

**Date:** 2026-12-10 · **Status:** ✅ real binding, tests green
**Facts source:** https://github.com/tink-ab/tink-link-web-payment-example (MIT)
**API base:** `https://api.tink.com` · **Link:** `https://link.tink.com`
**Auth:** OAuth2 client_credentials (`POST /api/v1/oauth/token`)

---

## 1. Sach / reality check

Row #355 ka URL `tinkoff/*` **galat org** hai (Tinkoff = Russian bank).
Sahi Tink = Tink AB (`tink-ab`, 44 repos): iOS/Android Link SDKs + web examples;
**koi official Python SDK nahi**. Is liye official MIT web-payment example se
protocol facts verify kiye:

- `POST https://api.tink.com/api/v1/oauth/token`
  form: `client_id`, `client_secret`, `grant_type=client_credentials`, `scope`
- `POST /api/v1/payments/requests` (payment request)
- `GET /api/v1/payments/requests/{id}/transfers` (transfer status)
- Tink Link hosted flow (`link.tink.com/1.0/transactions/connect-accounts`)

## 2. Files

| File | Role |
|---|---|
| `brain/tink_integration.py` | native Tink client (9 functions, token cache) |
| `brain/tool_registry.py` | 8 `tink_*` tools (lazy) |
| `tests/test_tink_real.py` | 8 offline tests |
| `docs/REAL_INTEGRATION_355_TINK.md` | ye doc |

## 3. Capabilities

| Tool | Action |
|---|---|
| `tink_status` / `tink_config_summary` | self-check, secret-free config |
| `tink_link_url` | Tink Link connect-accounts URL builder (pure) |
| `tink_get_access_token` | client_credentials token (memory-cached, never logged) |
| `tink_clear_token_cache` | clear in-memory cache |
| `tink_create_payment_request` | `POST /api/v1/payments/requests` (gated) |
| `tink_get_transfers` | `GET /api/v1/payments/requests/{id}/transfers` |
| `tink_api_get` | generic documented GET with bearer token |

## 4. Safety

- **Sandbox default:** `TINK_ENV` unset → `sandbox`.
- **Production gate:** `TINK_ENV=production` + `TINK_ALLOW_LIVE=1`.
- **Payments gate:** production payments need `TINK_ALLOW_PAYMENTS=1` (Tier 3).
- Tokens sirf memory mein cache hote hain; disk/log par kabhi nahi.
- Secrets env se: `TINK_CLIENT_ID`, `TINK_CLIENT_SECRET`.
- Tests bilkul offline.

## 5. Verification

```
python -m pytest tests/test_tink_real.py -q   ->  8 passed
```

## 6. Limits (honest)

1. Live calls ke liye Tink Console se client_id/secret chahiye — is env mein nahi.
2. AIS endpoints (accounts/transactions) ke exact paths verify nahi kiye, is liye
   `tink_api_get` generic rakha (fabricated endpoint names se behtar).
3. Tink Link URL format docs/example pattern par based hai; live redirect test
   credentials ke bina possible nahi.
