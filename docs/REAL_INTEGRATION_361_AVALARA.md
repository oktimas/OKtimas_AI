# Real Integration #361 — Avalara AvaTax

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Official SDK:** https://github.com/avadev/AvaTax-REST-V2-Python-SDK
**Licence:** Apache-2.0 · **Package:** `avalara==26.12.1` (PyPI)
**Envs:** sandbox / production (AvaTax REST v2)

---

## 1. Sach / reality check

Row ka URL `avade/avatax-rest-v2-python-sdk` 404 hai — actual official repo
`avadev/AvaTax-REST-V2-Python-SDK` (Apache-2.0) hai, PyPI package `avalara`.
Isi ko integrate kiya.

SDK facts (README + introspection):
- `AvataxClient(app_name, app_version, machine_name, environment)`
- `client.add_credentials(username, password)` → Basic auth
- `client.ping()`, `client.create_transaction(model)`,
  `get_transaction_by_code(companyCode, transactionCode)`,
  `void_transaction(companyCode, transactionCode, model)`,
  `download_tax_rates_by_zip_code(date)` — 532 methods total

## 2. Files

| File | Role |
|---|---|
| `brain/avalara_integration.py` | SDK wrapper (7 functions) |
| `brain/tool_registry.py` | 6 `avalara_*` tools (lazy) |
| `tests/test_avalara_real.py` | 5 offline tests |
| `requirements.txt` | `avalara==26.12.1` (sdist build note) |
| `docs/REAL_INTEGRATION_361_AVALARA.md` | ye doc |

## 3. Capabilities

| Tool | Kaam |
|---|---|
| `avalara_status` / `avalara_config_summary` | self-check, secret-free config |
| `avalara_ping` | connectivity/auth ping |
| `avalara_create_transaction` | tax document create |
| `avalara_get_transaction` | get by code |
| `avalara_void_transaction` | void tax document |
| `avalara_tax_rates_by_zip` | tax rates download by zip |

## 4. Safety

- **Sandbox default:** `AVALARA_ENV` unset → `sandbox`.
- **Production gate:** `AVALARA_ENV=production` + `AVALARA_ALLOW_LIVE=1` (Tier 3).
- Credentials env se: `AVALARA_USERNAME`, `AVALARA_PASSWORD`; never logged.
- Offline tests: client construction + Basic auth verification (no network).

## 5. Verification

```
python -m unittest discover -s tests -p "test_avalara_real.py" -v
-> Ran 5 tests ... OK (2.6s)
```

## 6. Limits (honest)

1. Live calls ke liye Avalara account/license key chahiye — is env mein nahi.
2. PyPI par sirf sdist mila; install ne build kiya (`pip install avalara`).
3. SDK ke 532 methods mein se sirf core tax flows wrap kiye; baqi generic
   `_call` pattern se extend ho sakte hain (method name + args).
