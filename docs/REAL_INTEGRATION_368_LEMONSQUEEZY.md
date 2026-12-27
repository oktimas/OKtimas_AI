# Real Integration #368 — Lemon Squeezy

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Facts source:** https://github.com/lmsqueezy/lemonsqueezy.js (MIT, official JS SDK)
**API:** `https://api.lemonsqueezy.com/v1/*` — JSON:API, `Authorization: Bearer`

---

## 1. Sach / reality check

Lemon Squeezy org (9 repos) mein official **Python SDK nahi** (JS SDK + Swift lib).
Official JS SDK source se facts verify kiye:

- Base URL: `https://api.lemonsqueezy.com` (paths `/v1/...`)
- Headers: `Accept` + `Content-Type: application/vnd.api+json`, Bearer API key
- Endpoints: users/me, stores, customers, products, variants, orders,
  subscriptions, license-keys, checkouts, usage-records
- Webhook: `X-Signature` = hex HMAC-SHA256(raw_body, signing_secret)

Is liye native httpx client (koi code copy nahi).

## 2. Files

| File | Role |
|---|---|
| `brain/lemonsqueezy_integration.py` | native REST client (17 functions) |
| `brain/tool_registry.py` | 16 `lemonsqueezy_*` tools (lazy) |
| `tests/test_lemonsqueezy_real.py` | 8 offline tests (HMAC verify included) |
| `docs/REAL_INTEGRATION_368_LEMONSQUEEZY.md` | ye doc |

## 3. Capabilities

| Tool | Endpoint / action |
|---|---|
| `lemonsqueezy_status` / `lemonsqueezy_config_summary` | self-check |
| `lemonsqueezy_verify_signature` | webhook HMAC verify (offline) |
| `lemonsqueezy_get_me` | `GET /v1/users/me` |
| `lemonsqueezy_list_stores` | `GET /v1/stores` |
| `lemonsqueezy_list_customers` / `lemonsqueezy_get_customer` | customers |
| `lemonsqueezy_list_products` / `lemonsqueezy_list_variants` | catalog |
| `lemonsqueezy_list_orders` | orders |
| `lemonsqueezy_list_subscriptions` / `lemonsqueezy_get_subscription` | subscriptions |
| `lemonsqueezy_list_license_keys` | license keys |
| `lemonsqueezy_create_checkout` | `POST /v1/checkouts` (write gate) |
| `lemonsqueezy_update_subscription` / `lemonsqueezy_cancel_subscription` | PATCH (write gate) |

## 4. Safety

- **Sandbox default:** `LEMONSQUEEZY_ENV` unset → `sandbox` (test-mode key).
- **Production gate:** `LEMONSQUEEZY_ENV=production` + `LEMONSQUEEZY_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `LEMONSQUEEZY_ALLOW_WRITE=1` (POST/PATCH).
- API key env se: `LEMONSQUEEZY_API_KEY`; signing secret: `LEMONSQUEEZY_SIGNING_SECRET`.
- Tests offline.

## 5. Verification

```
python -m unittest discover -s tests -p "test_lemonsqueezy_real.py" -v
-> Ran 8 tests ... OK (0.6s)
```

## 6. Limits (honest)

1. Official Python SDK na hone ki wajah se native client hai — live contract-test
   ke liye API key chahiye (is env mein nahi).
2. Webhook signature format docs-based (Laravel-style `X-Signature` HMAC-SHA256 hex);
   live webhook se pehle verify karna behtar hai.
3. License activation/validation API (`/v1/licenses/*`) abhi wrap nahi ki.
