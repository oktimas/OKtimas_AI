# Real Integration #351 — Plaid (`plaid/plaid-python`)

**Date:** 2026-12-10 · **Status:** ✅ real binding, tests green
**Repo:** https://github.com/plaid/plaid-python · **License:** MIT
**Attribution:** MIT — Copyright (c) 2014-2021 Plaid Inc. <support@plaid.com>
**Package:** `plaid-python==48.0.0` (PyPI) · **Clone:** `external_clones/plaid__plaid-python`

---

## 1. Kya banaya

Pichhli B3 wave mein Plaid sirf **spec/ledger** tha (koi asli API function nahi).
Ab ye ek **real Plaid API binding** hai OKTIMAS ke andar:

| File | Role |
|---|---|
| `brain/plaid_integration.py` | Real client + 16 functions (requests, errors, guards) |
| `brain/tool_registry.py` | 12 naye tools registered (`plaid_*`), lazy + safe |
| `tests/test_plaid_real.py` | 9 offline tests (no network) |
| `requirements.txt` | `plaid-python==48.0.0` pinned |

### SDK note
Plaid v48 naya Fern-generated client deta hai, aur purana SDK
`plaid.legacy` ke naam se officially ship hota hai (README ka migration
surface). Module `plaid.legacy` par explicitly bound hai — wahi surface jo
official README ke saare examples use karte hain.

## 2. API surface (real Plaid endpoints)

| Tool | Plaid endpoint | Kaam |
|---|---|---|
| `plaid_sdk_status` | — | availability, version, env truth |
| `plaid_create_link_token` | `/link/token/create` | Link flow ka entry token |
| `plaid_create_sandbox_public_token` | `/sandbox/public_token/create` | sandbox test item (koi real bank login nahi) |
| `plaid_exchange_public_token` | `/item/public_token/exchange` | public_token → access_token |
| `plaid_get_accounts` | `/accounts/get` | bank/credit/loan/investment accounts |
| `plaid_get_balance` | `/accounts/balance/get` | real-time balances |
| `plaid_get_transactions` | `/transactions/get` | date-range transactions (paginated) |
| `plaid_sync_transactions` | `/transactions/sync` | cursor-based incremental sync |
| `plaid_get_identity` | `/identity/get` | owner name/email/phone/address |
| `plaid_get_institutions` | `/institutions/get` | institution directory |
| `plaid_item_remove` | `/item/remove` | item revoke |
| `plaid_get_webhook_verification_key` | `/webhook_verification_key/get` | webhook JWK verify ke liye |

Har function `{"ok": bool, ...}` return karta hai — kabhi exception nahi
phenkta. Plaid API errors `error_type` / `error_code` / `error_message` /
`request_id` ke saath aate hain.

## 3. Safety (non-negotiable)

- **Sandbox default:** `PLAID_ENV` unset → `sandbox` (host `https://sandbox.plaid.com`).
- **Production double gate:** `PLAID_ENV=production` **aur**
  `OKTIMAS_ALLOW_LIVE_PLAID=1` — warna refuse (Tier 3 live-money rule).
- **Secrets sirf env se:** `PLAID_CLIENT_ID`, `PLAID_SECRET`; kabhi log,
  memory ya response mein nahi jaate.
- **Money movement nahi:** `transfer` / `payment_initiation` products
  intentionally implement nahi kiye (Tier 3, per-call approval chahiye).
- **Offline tests:** koi network call test mein nahi.

## 4. Usage

```python
from brain.tool_registry import TOOLS

TOOLS["plaid_sdk_status"]["func"]()          # installed? version? env?
TOOLS["plaid_get_institutions"]["func"](country_codes=["US"], count=5)

# sandbox flow:
TOOLS["plaid_create_sandbox_public_token"]["func"](institution_id="ins_109508")
TOOLS["plaid_exchange_public_token"]["func"](public_token="public-sandbox-...")
TOOLS["plaid_get_accounts"]["func"](access_token="access-sandbox-...")
TOOLS["plaid_sync_transactions"]["func"](access_token="access-sandbox-...", cursor="")
```

`.env` (gitignored):
```
PLAID_CLIENT_ID=...
PLAID_SECRET=...
PLAID_ENV=sandbox
```

## 5. Verification

```
python -m pytest tests/test_plaid_real.py -q   ->  9 passed
```

Tests cover: MIT/repo truth, credential refusal, production Tier 3 gate,
sandbox default host, bad `PLAID_ENV`, empty-token guards, memory helpers.

## 6. Limits (honest)

1. Live Plaid calls ke liye user ke apne Plaid sandbox/production credentials
   chahiye — is environment mein setup nahi hain, is liye network path
   tests se verify nahi hua (sirf guards + config).
2. Plaid ke money-moving products (Transfer, Payment Initiation) abhi
   implement nahi — safety ke liye.
3. `plaid-python` install ne kuch shared deps update kiye; `httpx` ko
   `0.28.1` par wapas pin kiya (supabase `<0.29` requirement) — is ke
   baad poora suite dobara chalana hai.
