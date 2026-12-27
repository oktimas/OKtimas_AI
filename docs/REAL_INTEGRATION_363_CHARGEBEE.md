# Real Integration #363 — Chargebee

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Official SDK:** https://github.com/chargebee/chargebee-python
**Licence:** MIT · **Package:** `chargebee==3.34.0` (PyPI)

---

## 1. Sach / reality check

Chargebee SDK v3 ka API purane `chargebee.configure()` se badal gaya hai.
Verified usage:

```python
from chargebee.main import Chargebee
client = Chargebee(api_key, site)          # endpoint: {site}.chargebee.com
client.Subscription.list() / .retrieve(id) / .create(params) / .cancel(id, params)
client.Customer.list() / .retrieve(id) / .create(params)
client.Invoice.list() / .retrieve(id)
```

## 2. Files

| File | Role |
|---|---|
| `brain/chargebee_integration.py` | SDK v3 wrapper (11 functions) |
| `brain/tool_registry.py` | 10 `chargebee_*` tools (lazy) |
| `tests/test_chargebee_real.py` | 6 offline tests |
| `docs/REAL_INTEGRATION_363_CHARGEBEE.md` | ye doc |

## 3. Capabilities

| Tool | SDK call |
|---|---|
| `chargebee_status` / `chargebee_config_summary` | self-check |
| `chargebee_list_subscriptions` | `Subscription.list` |
| `chargebee_get_subscription` | `Subscription.retrieve` |
| `chargebee_create_subscription` | `Subscription.create` (write gate) |
| `chargebee_cancel_subscription` | `Subscription.cancel` (write gate) |
| `chargebee_list_customers` | `Customer.list` |
| `chargebee_get_customer` | `Customer.retrieve` |
| `chargebee_create_customer` | `Customer.create` (write gate) |
| `chargebee_list_invoices` | `Invoice.list` |
| `chargebee_get_invoice` | `Invoice.retrieve` |

## 4. Safety

- **Sandbox default:** `CHARGEBEE_ENV` unset → sandbox label.
- **Production gate:** `CHARGEBEE_ENV=production` + `CHARGEBEE_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `CHARGEBEE_ALLOW_WRITE=1`.
- Secrets env se: `CHARGEBEE_API_KEY`, `CHARGEBEE_SITE`; never logged.
- Offline tests: client construction + gates (no network).

## 5. Verification

```
python -m unittest discover -s tests -p "test_chargebee_real.py" -v
-> Ran 6 tests ... OK (4.7s)
```

## 6. Limits (honest)

1. Live calls ke liye Chargebee site + API key chahiye — is env mein nahi.
2. SDK v3 typed params objects use karta hai; module plain dicts pass karta hai
   (SDK inhein normally accept karta hai, lekin complex create payloads ke liye
   params classes behtar hain).
3. Sandbox/production label: Chargebee host site-name se determine hota hai;
   gate sirf "production" label par lagta hai.
