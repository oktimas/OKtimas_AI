# Real Integration #359 — Visa (VDP X-Pay + Visa Direct)

**Date:** 2026-12-18 · **Status:** ✅ real binding, tests green
**Facts source:** https://github.com/visa/ai (`packages/api-client`, MIT)
**Licence:** MIT · **Hosts:** `https://sandbox.api.visa.com` (sandbox) / `https://api.visa.com`
**Note:** Visa Direct ka koi public repo/OpenAPI spec nahi; Visa org (16 repos)
mein sirf AI/product toolkits hain. Auth + request logic official MIT source se
verify kiya.

---

## 1. Kya verify hua (source se)

`packages/api-client/src/x-pay-token.ts`:

```
token = "xv2:{timestamp}:{hex HMAC-SHA256(sharedSecret, preHash)}"
preHash = timestamp + resourcePath + queryParams + requestBody
resourcePath = pathname minus leading "/vdp/" or "/vacp/" (then leading "/")
queryParams  = URL search without leading "?"
```

`src/config.ts` env names: `VISA_API_BASE_URL`, `VISA_VDP_API_KEY`,
`VISA_VDP_API_KEY_SS`; mTLS: `VISA_VDP_USER_ID`, `VISA_VDP_PASSWORD`,
`VISA_VDP_CLIENT_CERT_PATH`, `VISA_VDP_PRIVATE_KEY_PATH` (+ optional CA).
Connectivity endpoint: `GET /vdp/helloworld`.

MLE (`src/mle.ts`, RSA-OAEP-256 + A128GCM JWE) documented hai lekin
`jwcrypto`/`node-jose` ke bina implement nahi kiya — **honest limit** (module
`mle_supported: false` batata hai).

## 2. Files

| File | Role |
|---|---|
| `brain/visa_integration.py` | X-Pay token + VDP client + Visa Direct push (8 functions) |
| `brain/tool_registry.py` | 7 `visa_*` tools (lazy) |
| `tests/test_visa_real.py` | 9 offline tests (HMAC vector included) |
| `docs/REAL_INTEGRATION_359_VISA.md` | ye doc |

## 3. Capabilities

| Tool | Kaam |
|---|---|
| `visa_status` / `visa_config_summary` | self-check, secret-free config |
| `visa_xpay_token` | X-Pay HMAC token (verified algorithm, offline) |
| `visa_prepare_request` | URL (`?apikey=`) + `x-pay-token` + `x-request-id` |
| `visa_vdp_request` | VDP HTTP call (optional mTLS) |
| `visa_test_connection` | `GET /vdp/helloworld` |
| `visa_direct_push_funds` | `POST /visadirect/fundstransfer/v1/pushfundstransactions` (Tier 3) |

## 4. Safety

- **Sandbox default:** `VISA_ENV` unset → sandbox base.
- **Production gate:** `VISA_ENV=production` + `VISA_ALLOW_LIVE=1`.
- **Payments gate:** `VISA_ALLOW_PAYMENTS=1` (Tier 3 money rail).
- Secrets env se; never logged. mTLS optional via env cert/key paths.
- Tests offline; HMAC vector independently computed.

## 5. Verification

```
python -m unittest discover -s tests -p "test_visa_real.py" -v
-> Ran 9 tests ... OK (2.0s)
```

## 6. Limits (honest)

1. Visa Direct ka exact endpoint path docs-based hai (repo mein nahi);
   caller apna project/version verify kare. Auth layer verified hai.
2. MLE encryption abhi nahi (jwcrypto missing) — `mle_supported: false`.
3. Live calls ke liye Visa Developer credentials chahiye; is env mein nahi.
