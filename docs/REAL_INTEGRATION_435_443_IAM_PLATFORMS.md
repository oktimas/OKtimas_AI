# Real Integration #435–#443 — IAM / Authorization Platforms

**Date:** 2026-12-20 · **Status:** ✅ clean-room native clients, tests green
**Module:** `brain/iam_platforms_integration.py` · **Tests:** `tests/test_iam_platforms_real.py`

---

## 1. Sach / reality check

Pehle ki `keycloak_integration.py`, `casdoor_integration.py`, `supertokens_core_integration.py`,
`kratos_integration.py`, `hydra_integration.py`, `oso_integration.py`, `opal_integration.py`,
`openfga_integration.py`, `spicedb_integration.py` sirf **shallow (memory/info)** modules
thi (HTTP code nahi). Ab ek clean-room native module 9 platforms ke asli REST/GraphQL
endpoints se baat karta hai:

| Row | Platform | Auth | Key endpoints |
|---|---|---|---|
| 435 | Keycloak | OIDC client_credentials → Bearer | `/{realm}/protocol/openid-connect/token`, `/admin/realms/{realm}/users|clients|groups`, `/.well-known/openid-configuration` |
| 436 | Casdoor | client_credentials → Bearer | `/api/login`, `/api/get-users`, `/api/get-organizations`, `/api/get-applications` |
| 437 | SuperTokens | `api-key` header | `/hello`, generic `supertokens_api(method, path, body)` |
| 438 | Ory Kratos | Bearer (optional) | `/health/ready`, `/admin/identities`, `/schemas` |
| 439 | Ory Hydra | Bearer (optional) | `/health/ready`, `/admin/clients`, `/admin/clients/{id}` |
| 440 | Oso Cloud | Bearer API key | `POST /v1/authorize` (actor/action/resource/context) |
| 441 | Permit.io | Bearer API key | `POST /v2/facts/{proj}/{env}/permission_check`, `GET .../users` |
| 442 | OpenFGA | optional Bearer | `GET /stores`, `POST /stores`, `/stores/{id}/check|write|read` |
| 443 | SpiceDB | Bearer token | `POST /v1/permissions/check|write`, `GET /v1/schema/read` |

Koi upstream code copy nahi (Apache-2.0 repos; clean-room).

## 2. Files

| File | Role |
|---|---|
| `brain/iam_platforms_integration.py` | 9 platform clients + pure request builder (32 functions) |
| `brain/tool_registry.py` | 31 tools (`iam_*`, `keycloak_*`, `casdoor_*`, `supertokens_*`, `kratos_*`, `hydra_*`, `oso_*`, `permit_*`, `openfga_*`, `spicedb_*`) |
| `tests/test_iam_platforms_real.py` | 11 offline tests |
| `docs/REAL_INTEGRATION_435_443_IAM_PLATFORMS.md` | ye doc |

Purane shallow tools (`keycloak`, `openfga` waghera) chhede nahi — naye distinct
tool names se hain.

## 3. Safety

- **Sandbox default:** `IAM_ENV` unset → `sandbox`.
- **Production gate:** `IAM_ENV=production` + `IAM_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `IAM_ALLOW_WRITE=1` (OpenFGA create/write, SpiceDB write, SuperTokens POST/PUT/DELETE).
- Secrets env se only; never logged. Tokens memory-cached (Keycloak/Casdoor).
- Tests offline: pure request builder + gates.

## 4. Verification

```
python -m unittest discover -s tests -p "test_iam_platforms_real.py" -v
-> Ran 11 tests ... OK
```

## 5. Limits (honest)

1. Live calls ke liye har platform ka URL + credentials chahiye (is env mein nahi).
2. Casdoor login payload `grant_type=client_credentials` sab versions mein supported
   na ho (password/username flow alag ho sakta hai) — token extraction best-effort.
3. Keycloak admin REST ke liye service-account client ko realm-admin role chahiye.
4. Permit.io/SpiceDB/OpenFGA endpoint paths unke public HTTP API docs par based hain.
