# Real Integration #357 — MX Platform

**Date:** 2026-12-16 · **Status:** ✅ real binding, tests green
**Official SDK:** https://github.com/mxenabled/mx-platform-python · **License:** MIT
**Package:** `mx-platform-python==1.12.0` (PyPI, 416 KB wheel)
**Hosts:** `https://int-api.mx.com` (sandbox) · `https://api.mx.com` (production)

---

## 1. Sach / reality check

Row #357 `mxenabled/*` org hai (100 repos). Org mein **official Python SDK**
maujood hai: `mx-platform-python` (MIT). Ye generated SDK hai (urllib3 +
pydantic-style models). PyPI par bhi published hai.

Environment note: SDK `pydantic<2` declare karta hai, env par pydantic 2.14.4
hai — models import/use test kiye, deprecation warnings ke saath chal rahe hain.
Is liye `--no-deps` install kiya (shared pins na tootein).

## 2. Files

| File | Role |
|---|---|
| `brain/mx_integration.py` | official SDK wrapper (10 functions, lazy client) |
| `brain/tool_registry.py` | 9 `mx_*` tools (lazy) |
| `tests/test_mx_real.py` | 6 offline tests |
| `requirements.txt` | `mx-platform-python==1.12.0` + pydantic note |
| `docs/REAL_INTEGRATION_357_MX.md` | ye doc |

## 3. Capabilities

| Tool | SDK call |
|---|---|
| `mx_status` / `mx_config_summary` | self-check, secret-free config |
| `mx_list_users` | `UsersApi.list_users` |
| `mx_read_user` | `UsersApi.read_user` |
| `mx_create_user` | `UsersApi.create_user` (write gate) |
| `mx_list_members` | `MembersApi.list_members` |
| `mx_list_accounts` | `AccountsApi.list_user_accounts` |
| `mx_list_transactions` | `TransactionsApi.list_transactions` |
| `mx_list_institutions` | `InstitutionsApi.list_institutions` |

Auth: HTTP Basic — `username` = Client ID, `password` = API Key (dashboard.mx.com).

## 4. Safety

- **Sandbox default:** `MX_ENV` unset → `https://int-api.mx.com`.
- **Production gate:** `MX_ENV=production` + `MX_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `MX_ALLOW_WRITE=1` (create_user).
- Secrets env se: `MX_CLIENT_ID`, `MX_API_KEY`; never logged.
- Tests offline (SDK import + guards, no network).

## 5. Verification

```
python -m unittest discover -s tests -p "test_mx_real.py" -v
-> Ran 6 tests ... OK (38.2s incl. SDK import)
```

## 6. Limits (honest)

1. Live calls ke liye MX Client ID + API Key chahiye — is env mein nahi.
2. SDK pydantic v1-style hai; env pydantic 2 par warnings aati hain (models
   kaam karte hain, lekin future SDK updates track karni hongi).
3. Sirf read + create_user implement kiya; members/aggregation write flows
   (create_member, aggregate) intentionally abhi nahi (external state).
