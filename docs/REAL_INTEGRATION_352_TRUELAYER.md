# Real Integration #352 — TrueLayer (`truelayer-signing` + native REST)

**Date:** 2026-12-10 · **Status:** ✅ real binding, tests green
**Repo:** https://github.com/TrueLayer/truelayer-signing · **License:** Apache-2.0 OR MIT
**Package:** `truelayer-signing==0.4.0` · **Clone:** deferred (USB clone stalled; PyPI install used)

---

## 1. Sach / reality check

Row #352 ka URL `truelayer/truelayer-python` **exist nahi karta**. GitHub org scan
(TrueLayer, 100 repos) aur PyPI verify kiya:

- TrueLayer official Python artifact = **`truelayer-signing`** (request/webhook signing).
- Open Banking / Data / Payments APIs ke liye koi official Python API client nahi
  (.NET, Java, PHP, Rust, JS, iOS/Android SDKs hain — Python nahi).
- Is liye honest professional integration = **official signing library + native
  REST client (httpx)**.

## 2. Files

| File | Role |
|---|---|
| `brain/truelayer_integration.py` | 17 functions: auth URL, token exchange/refresh, data API, signing, webhooks, payments |
| `brain/tool_registry.py` | 15 `truelayer_*` tools registered (lazy) |
| `tests/test_truelayer_real.py` | 10 offline tests (no network) |
| `requirements.txt` | `truelayer-signing==0.4.0` pinned + cryptography note |
| `docs/REAL_INTEGRATION_352_TRUELAYER.md` | ye doc |

## 3. API surface

| Tool | Endpoint / action |
|---|---|
| `truelayer_auth_url` | hosted auth URL builder (pure, offline) |
| `truelayer_exchange_code` | `POST /connect/token` (authorization_code) |
| `truelayer_refresh` | `POST /connect/token` (refresh_token) |
| `truelayer_get_me` | `GET /data/v1/me` |
| `truelayer_get_accounts` | `GET /data/v1/accounts` |
| `truelayer_get_account` | `GET /data/v1/accounts/{id}` |
| `truelayer_get_balance` | `GET /data/v1/accounts/{id}/balance` |
| `truelayer_get_transactions` | `GET /data/v1/accounts/{id}/transactions?from&to` |
| `truelayer_get_cards` | `GET /data/v1/cards` |
| `truelayer_get_card_transactions` | `GET /data/v1/cards/{id}/transactions` |
| `truelayer_sign_request` | `Tl-Signature` header (official `sign_with_pem`) |
| `truelayer_verify_webhook` | `Tl-Signature` verify (PEM or JWKS) |
| `truelayer_create_payment` | `POST /payments/v1/payments` (signed, gated) |
| `truelayer_get_payment` | `GET /payments/v1/payments/{id}` |
| `truelayer_status` / `truelayer_config_summary` | self-check, secret-free config |

## 4. Safety

- **Sandbox default:** `TRUELAYER_ENV` unset → `sandbox`
  (`https://auth.truelayer-sandbox.com`, `https://api.truelayer-sandbox.com`).
- **Production gate:** `TRUELAYER_ENV=production` + `TRUELAYER_ALLOW_LIVE=1`
  warna refuse (Tier 3).
- **Payments gate:** production payments ko extra `TRUELAYER_ALLOW_PAYMENTS=1`
  chahiye (Tier 3, real money).
- **Secrets sirf env se:** `TRUELAYER_CLIENT_ID`, `TRUELAYER_CLIENT_SECRET`,
  signing key `TRUELAYER_SIGNING_KID` + `TRUELAYER_SIGNING_PRIVATE_KEY` /
  `TRUELAYER_SIGNING_KEY_FILE` (PEM). Kabhi log/return nahi.
- **Offline tests:** sirf pure functions + local sign/verify.

## 5. Verification evidence

```
python -m pytest tests/test_truelayer_real.py -q   ->  10 passed
```

Signing proof (cryptography 50.0.2 ke saath, package ka declared cap `<50`
ke bawajood):

```
sign_with_pem(kid, EC-P521 private PEM) -> Tl-Signature len=285
verify_with_pem(public PEM)             -> OK
tampered body                           -> rejected
```

## 6. Usage

```python
from brain.tool_registry import TOOLS

TOOLS["truelayer_status"]["func"]()
TOOLS["truelayer_auth_url"]["func"](redirect_uri="https://app.example/cb", client_id="cid")

# token exchange (requires env creds; sandbox default)
TOOLS["truelayer_exchange_code"]["func"](code="...", redirect_uri="https://app.example/cb")
TOOLS["truelayer_get_accounts"]["func"](access_token="...")
TOOLS["truelayer_get_balance"]["func"](access_token="...", account_id="...")

# webhook verify (offline with public PEM)
TOOLS["truelayer_verify_webhook"]["func"](
    tl_signature="...", body='{...}', public_key_pem="-----BEGIN PUBLIC KEY-----...")
```

## 7. Limits (honest)

1. Live API calls ke liye user ke TrueLayer sandbox/production client
   credentials chahiye; is environment mein nahi hain — is liye sirf guards,
   URL builder aur signing tests verify hue.
2. Payments create ka network path live creds ke bina verify nahi hua;
   production gate block tests se proven hai.
3. `truelayer-signing` ka declared `cryptography<50` cap environment
   (cryptography 50.0.2) se match nahi karta — sign/verify locally proven,
   lekin `pip install -r requirements.txt` cryptography downgrade ki koshish
   kar sakta hai; `--no-deps` recommended.
4. Repo clone USB hang ki wajah se defer hua; PyPI package asli source hai
   (license GitHub API + PyPI se verified).
