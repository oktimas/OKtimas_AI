# Real Integration #354 — Salt Edge (API v6, signed REST)

**Date:** 2026-12-10 · **Status:** ✅ real binding, tests green
**Facts source:** https://github.com/saltedge/saltedge-examples (`python/`)
**Base URL:** `https://www.saltedge.com/api/v6`
**Auth:** `App-id`, `Secret`, `Expires-at`, `Signature` (RSA-PKCS1v15-SHA256)

---

## 1. Sach / reality check

Row #354 `saltedge/*` org hai. Org scan (13 repos): iOS/Android SDKs, examples,
demo apps — **koi official Python SDK nahi**. Official examples repo current
API **V6** support karta hai (v5 examples `v5` branch par).

Protocol facts official example se verify kiye:

- Signature message: `"{expire}|{METHOD}|{full_url}|{payload}"`
- Header: `base64(RSA_PKCS1v15_SHA256(message))`
- Request headers: `App-id`, `Secret`, `Expires-at`, `Content-type`, `Accept`, `Signature`
- Webhook/callback verify: RSA public key (PKCS1v15/SHA256)

Is liye clean-room native client banaya (koi code copy nahi, sirf protocol facts).

## 2. Files

| File | Role |
|---|---|
| `brain/saltedge_integration.py` | signing + native v6 client (16 functions) |
| `brain/tool_registry.py` | 14 `saltedge_*` tools (lazy) |
| `tests/test_saltedge_real.py` | 9 offline tests (RSA round-trip included) |
| `docs/REAL_INTEGRATION_354_SALTEDGE.md` | ye doc |

## 3. Capabilities

| Tool | Action |
|---|---|
| `saltedge_status` / `saltedge_config_summary` | self-check, secret-free config |
| `saltedge_signature` | RSA-SHA256 `expire|METHOD|url|payload` signature |
| `saltedge_verify_webhook` | public-PEM signature verification |
| `saltedge_get_countries` | `GET /countries` |
| `saltedge_list_customers` | `GET /customers` |
| `saltedge_list_connections` | `GET /connections` |
| `saltedge_get_connection` | `GET /connections/{id}` |
| `saltedge_list_accounts` | `GET /accounts` |
| `saltedge_list_transactions` | `GET /transactions` |
| `saltedge_list_providers` | `GET /providers` |
| `saltedge_create_customer` | `POST /customers` (write gate) |
| `saltedge_create_connect_session` | `POST /connections/connect` (sandbox flag, write gate) |
| `saltedge_delete_connection` | `DELETE /connections/{id}` (write gate) |

## 4. Safety

- **Reads** (GET) allowed in sandbox mode.
- **Writes** require `SALTEDGE_ALLOW_WRITE=1` (external state mutate hota hai).
- **Production** requires `SALTEDGE_ALLOW_LIVE=1` (Tier 3).
- **Connect sessions** default `sandbox: true`.
- Private key + secret sirf env se: `SALTEDGE_APP_ID`, `SALTEDGE_SECRET`,
  `SALTEDGE_PRIVATE_KEY` / `SALTEDGE_PRIVATE_KEY_FILE`. Kabhi log/return nahi.
- Tests bilkul offline: generated RSA key se sign → verify round-trip.

## 5. Verification

```
python -m pytest tests/test_saltedge_real.py -q   ->  9 passed
```

Coverage: metadata, RSA sign/verify (+ tamper reject), signed header shape,
credential guard, write gate, production gate, input guards.

## 6. Limits (honest)

1. Live Salt Edge calls ke liye user ka App-id/Secret + private key chahiye
   (public key dashboard par register); is environment mein nahi hain.
2. Endpoint paths v6 docs/examples se liye gaye; kuch optional endpoints
   (payments/consents) abhi implement nahi — agla step.
3. `sandbox` semantics: connect session `sandbox: true` flag; API host same hai
   (Salt Edge ka separate sandbox host nahi).
