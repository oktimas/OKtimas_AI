# Real Integration #365 — Zuora

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Package:** `zuora-sdk==3.23.0` (PyPI, MIT) · **Hosts:** sandbox/production OAuth2
**Licence:** MIT

---

## 1. Sach / reality check

Zuora GitHub org (4 repos) mein koi Python SDK nahi; PyPI par official-looking
`zuora-sdk` 3.23.0 (MIT, generated API reference; pydantic v2) mila. Isi ko
integrate kiya (`--no-deps`: declares urllib3<2.1, env has 2.8).

Verified usage:
```python
cfg = zuora_sdk.Configuration(host=host, access_token=token)
client = zuora_sdk.ApiClient(cfg)
zuora_sdk.AccountsApi(client).get_account(account_key)
```

OAuth2: `POST {host}/oauth/token` (client_credentials) → access_token.

## 2. Files

| File | Role |
|---|---|
| `brain/zuora_integration.py` | SDK wrapper (8 functions) |
| `brain/tool_registry.py` | 8 `zuora_*` tools (lazy) |
| `tests/test_zuora_real.py` | 5 offline tests |
| `requirements.txt` | `zuora-sdk==3.23.0` + no-deps note |
| `docs/REAL_INTEGRATION_365_ZUORA.md` | ye doc |

## 3. Capabilities

| Tool | Kaam |
|---|---|
| `zuora_status` / `zuora_config_summary` | self-check |
| `zuora_auth_token` / `zuora_clear_token_cache` | OAuth2 token (memory-cached) |
| `zuora_get_account` | account details |
| `zuora_get_account_summary` | account summary |
| `zuora_get_account_payment_methods` | payment methods |
| `zuora_api_health` | API health volume summary |

## 4. Safety

- **Sandbox default:** `ZUORA_ENV` unset → apisandbox host.
- **Production gate:** `ZUORA_ENV=production` + `ZUORA_ALLOW_LIVE=1` (Tier 3).
- Read-only helpers; writes intentionally omitted.
- Secrets env se: `ZUORA_CLIENT_ID`, `ZUORA_CLIENT_SECRET`; never logged.

## 5. Verification

```
python -m unittest discover -s tests -p "test_zuora_real.py" -v
-> Ran 5 tests ... OK (28.8s incl. SDK import)
```

## 6. Limits (honest)

1. Live calls ke liye Zuora OAuth client credentials chahiye — is env mein nahi.
2. SDK generated hai; pydantic v2 models import me slow (~28s) — lazy usage.
3. Writes (create/update account/subscription) abhi implement nahi (Tier 3).
