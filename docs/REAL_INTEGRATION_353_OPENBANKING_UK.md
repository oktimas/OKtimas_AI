# Real Integration #353 — Open Banking UK (OBIE)

**Date:** 2026-12-10 · **Status:** ✅ real binding, tests green
**Official artefact:** https://github.com/OpenBankingUK/directory-api-specs
**License:** MIT (LICENSE file verified; copied with attribution)
**Spec:** OpenAPI 3.0 — 19 paths / 48 schemas
**Local copy:** `external_clones/openbankinguk__directory-api-specs/`

---

## 1. Sach / reality check

Row #353 `openbankinguk/*` ek **org** hai, koi single repo nahi. Org scan (19 repos):

- `read-write-api-specs` — **koi license nahi** → us se code copy nahi kiya (rule).
- `directory-api-specs` — **MIT** ✅ → yehi official artifact bana.
- `conformance-suite` — MIT (22 MB Java test suite; clone nahi kiya).
- `read-write-api-docs-pub` — MIT lekin 135 MB docs; skip.

Read/Write (AISP/PISP) APIs ASPSP-hosted hain, mTLS + OAuth2 chahiye, aur unka
koi official Python SDK nahi. Is liye module do hisson mein hai:

1. **Spec layer** — official OBIE Directory spec se endpoints/schemas + offline
   `jsonschema` payload validation.
2. **FAPI client layer** — clean-room native client (httpx + mTLS) for the
   standard's AISP/PISP paths and mandatory headers.

## 2. Files

| File | Role |
|---|---|
| `brain/openbanking_uk_integration.py` | spec loader/validator + FAPI AISP/PISP client (16 functions) |
| `brain/tool_registry.py` | 14 `ob_uk_*` / `openbanking_uk_*` tools (lazy) |
| `tests/test_openbanking_uk_real.py` | 10 offline tests |
| `external_clones/openbankinguk__directory-api-specs/` | MIT spec copy (attribution) |
| `docs/REAL_INTEGRATION_353_OPENBANKING_UK.md` | ye doc |

## 3. Capabilities

| Tool | Kaam |
|---|---|
| `openbanking_uk_status` | self-check (spec present, paths/schemas, gates) |
| `ob_uk_spec_summary` | OpenAPI version/title/paths/schemas |
| `ob_uk_endpoints` | endpoint catalog + text filter |
| `ob_uk_schema` / `ob_uk_validate` | schema fetch + offline payload validation |
| `ob_uk_fapi_headers` | FAPI headers (financial id, interaction id, customer IP) |
| `ob_uk_aisp_accounts` | `/open-banking/v3.1/aisp/accounts` (+ one by id) |
| `ob_uk_aisp_balance` | `/accounts/{id}/balances` |
| `ob_uk_aisp_transactions` | `/accounts/{id}/transactions` (from/to booking datetime) |
| `ob_uk_aisp_beneficiaries` / `…direct_debits` / `…standing_orders` | account extras |
| `ob_uk_pisp_domestic_payment` | `/pisp/domestic-payments` (Tier 3 gate) |
| `ob_uk_pisp_payment_status` | payment status |

## 4. Safety

- **Sandbox default:** `OB_UK_ENV` unset → `sandbox`.
- **Production double gate:** `OB_UK_ENV=production` + `OB_UK_ALLOW_LIVE=1`.
- **Payments extra gate:** production PISP needs `OB_UK_ALLOW_PAYMENTS=1`.
- **mTLS optional:** `OB_UK_CERT_FILE` + `OB_UK_KEY_FILE` (+ `OB_UK_CA_FILE`);
  values env se, kabhi log/return nahi.
- **No network in tests.** HTTP calls ke liye caller `base_url` deta hai
  (ASPSP/Directory host hardcode nahi kiya — verified default nahi tha).

## 5. Verification

```
python -m pytest tests/test_openbanking_uk_real.py -q   ->  10 passed
```

Includes: spec summary (19/48), endpoint filter, schema lookup, valid/invalid
payload validation, FAPI header builder, base_url/token/account guards,
production Tier 3 gates.

## 6. Limits (honest)

1. Directory API ka live host + auth flow is environment mein verify nahi hua;
   is liye `base_url` explicit hai (galat default se behtar).
2. AISP/PISP network calls ke liye ASPSP-specific base URL, OAuth2 token aur
   mTLS certificates chahiye — user ke paas hain to kaam karega.
3. `read-write-api-specs` (wire specs) license-free hone ki wajah se vendor
   nahi kiye; client public standard ke paths/headers par based hai.
4. Directory spec v2.2 hai (jo repo mein hai); wire API v3.1 paths
   client mein use kiye gaye hain.
