# Real Integration #362 — TaxJar

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Facts source:** https://github.com/taxjar/taxjar-python (MIT)
**API:** TaxJar API v2 — sandbox `https://api.sandbox.taxjar.com/v2`,
production `https://api.taxjar.com/v2` · Auth: Bearer API key

---

## 1. Sach / reality check

Official Python SDK `taxjar==2.0.1` install fail hua: uska dependency
`jsonobject` C-extension hai jiska Python 3.15 wheel nahi aur source build fail
hota hai. TaxJar API simple JSON REST hai, is liye **native client** banaya
(koi SDK code copy nahi; sirf MIT-verified API facts).

## 2. Files

| File | Role |
|---|---|
| `brain/taxjar_integration.py` | native v2 client (11 functions) |
| `brain/tool_registry.py` | 10 `taxjar_*` tools (lazy) |
| `tests/test_taxjar_real.py` | 5 offline tests |
| `docs/REAL_INTEGRATION_362_TAXJAR.md` | ye doc |

## 3. Capabilities

| Tool | Endpoint |
|---|---|
| `taxjar_status` / `taxjar_config_summary` | self-check |
| `taxjar_categories` | `GET /categories` |
| `taxjar_rates_for_location` | `GET /rates/{zip}` |
| `taxjar_calculate_tax` | `POST /taxes` (write gate) |
| `taxjar_create_order` | `POST /transactions/orders` (write gate) |
| `taxjar_list_orders` | `GET /transactions/orders` |
| `taxjar_get_order` | `GET /transactions/orders/{id}` |
| `taxjar_create_refund` | `POST /transactions/refunds` (write gate) |
| `taxjar_list_customers` | `GET /customers` |

## 4. Safety

- **Sandbox default:** `TAXJAR_ENV` unset → sandbox host.
- **Production gate:** `TAXJAR_ENV=production` + `TAXJAR_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `TAXJAR_ALLOW_WRITE=1` (POST endpoints).
- API key env se: `TAXJAR_API_KEY`; never logged.
- Tests offline.

## 5. Verification

```
python -m unittest discover -s tests -p "test_taxjar_real.py" -v
-> Ran 5 tests ... OK (0.6s)
```

## 6. Limits (honest)

1. SDK install is environment-blocked (jsonobject/py3.15) — documented.
2. Native client endpoints TaxJar API v2 docs par based hain; live calls ke liye
   TaxJar API key chahiye (is env mein nahi).
3. Response shapes TaxJar ke JSON contract ke mutabiq hain, lekin live
   contract-test is env mein possible nahi.
