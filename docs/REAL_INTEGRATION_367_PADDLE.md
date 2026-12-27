# Real Integration #367 — Paddle (Billing v2)

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Official SDK:** https://github.com/PaddleHQ/paddle-python-sdk (Apache-2.0)
**Package:** `paddle-python-sdk==1.20.1` (PyPI, imports as `paddle_billing`)

---

## 1. Sach / reality check

Paddle org mein official Python SDK mila (`paddle-python-sdk`, Apache-2.0).
SDK v1.20 usage (verified locally):

```python
from paddle_billing import Client, Environment, Options
client = Client(api_key, options=Options(environment=Environment.SANDBOX))
client.customers.list() / .get(id)
client.transactions.list() / .get(id)
client.subscriptions.list() / .get(id) / .cancel(id, op) / .pause(id) / .resume(id)
client.products.list()
```

Note: `Client(api_key, environment=...)` purana style kaam nahi karta — v1.20 mein
`Options(environment=Environment.SANDBOX)` chahiye (verified).

## 2. Files

| File | Role |
|---|---|
| `brain/paddle_integration.py` | SDK wrapper (12 functions) |
| `brain/tool_registry.py` | 12 `paddle_*` tools (lazy) |
| `tests/test_paddle_real.py` | 6 offline tests |
| `requirements.txt` | `paddle-python-sdk==1.20.1` |
| `docs/REAL_INTEGRATION_367_PADDLE.md` | ye doc |

## 3. Capabilities

| Tool | SDK call |
|---|---|
| `paddle_status` / `paddle_config_summary` | self-check |
| `paddle_list_customers` / `paddle_get_customer` | customers |
| `paddle_list_transactions` / `paddle_get_transaction` | transactions |
| `paddle_list_subscriptions` / `paddle_get_subscription` | subscriptions |
| `paddle_list_products` | products |
| `paddle_cancel_subscription` / `paddle_pause_subscription` / `paddle_resume_subscription` | writes (gated) |

## 4. Safety

- **Sandbox default:** `PADDLE_ENV` unset → `Environment.SANDBOX`.
- **Production gate:** `PADDLE_ENV=production` + `PADDLE_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `PADDLE_ALLOW_WRITE=1` (cancel/pause/resume).
- API key env se: `PADDLE_API_KEY`; never logged.
- Offline tests: client construction + gates (no network).

## 5. Verification

```
python -m unittest discover -s tests -p "test_paddle_real.py" -v
-> Ran 6 tests ... OK (2.6s)
```

## 6. Limits (honest)

1. Live calls ke liye Paddle API key chahiye (sandbox key dashboard se) — is env mein nahi.
2. `paddle_cancel_subscription` ka operation object best-effort banta hai; SDK ke
   exact enum names version ke saath badal sakte hain (cancel call network par verify na hua).
3. Row #366 (Stripe Billing) already `stripe` package se integrated hai — skip.
