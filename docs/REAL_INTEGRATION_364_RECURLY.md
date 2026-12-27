# Real Integration #364 — Recurly

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Official SDK:** https://github.com/recurly/recurly-client-python (MIT)
**Package:** `recurly==4.81.0` (PyPI)

---

## 1. Sach / reality check

Official Recurly Python client (MIT) verify kiya aur install kiya.
Usage (verified locally):

```python
import recurly
client = recurly.Client(api_key='...')       # sandbox API key Recurly dashboard se
client.list_accounts() / get_account(id) / list_subscriptions() / get_subscription(id)
client.list_invoices() / get_invoice(number) / list_plans() / list_transactions()
```

Recurly sandbox API key alag hota hai; host same `v3.recurly.com`.

## 2. Files

| File | Role |
|---|---|
| `brain/recurly_integration.py` | SDK wrapper (14 functions) |
| `brain/tool_registry.py` | 13 `recurly_*` tools (lazy) |
| `tests/test_recurly_real.py` | 6 offline tests |
| `requirements.txt` | `recurly==4.81.0` |
| `docs/REAL_INTEGRATION_364_RECURLY.md` | ye doc |

## 3. Capabilities

| Tool | SDK call |
|---|---|
| `recurly_status` / `recurly_config_summary` | self-check |
| `recurly_list_accounts` / `recurly_get_account` | accounts |
| `recurly_list_subscriptions` / `recurly_get_subscription` | subscriptions |
| `recurly_list_invoices` / `recurly_get_invoice` | invoices |
| `recurly_list_plans` / `recurly_list_transactions` | plans/transactions |
| `recurly_list_account_notes` | account notes |
| `recurly_create_account` / `recurly_create_purchase` | writes (gated) |

## 4. Safety

- **Sandbox default:** `RECURLY_ENV` unset → sandbox label.
- **Production gate:** `RECURLY_ENV=production` + `RECURLY_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `RECURLY_ALLOW_WRITE=1`.
- API key env se: `RECURLY_API_KEY`; never logged.
- Offline tests: client construction + gates (no network).

## 5. Verification

```
python -m unittest discover -s tests -p "test_recurly_real.py" -v
-> Ran 6 tests ... OK (0.5s)
```

## 6. Limits (honest)

1. Live calls ke liye Recurly API key chahiye — is env mein nahi.
2. `create_account` / `create_purchase` payloads SDK ke typed resources expect
   karte hain (plain dict pass hota hai, lekin complex payloads ke liye
   `recurly.Account`/`recurly.Purchase` objects behtar hain).
3. `get_invoice` invoice number leta hai (uuid nahi) — Recurly API ke mutabiq.
