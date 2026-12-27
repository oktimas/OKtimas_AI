# Real Integration #372 — Magento 2 (Adobe Commerce)

**Date:** 2026-12-19 · **Status:** ✅ native REST client, tests green
**Licence:** clean-room native client (no code copied; Magento 2 REST docs)

---

## 1. Sach / reality check

Row #372 ka URL `magento/*` org hai; koi official Python REST SDK nahi.
PyPI `magento` (BSD-3, fulfilio) purana Magento 1-era Core API client hai —
Magento 2 REST ke liye suitable nahi. Is liye clean-room native client:
Magento 2 REST API + Bearer admin token.

Verified surface:
- `POST /rest/V1/integration/admin/token` `{username, password}` → token
- `GET /rest/V1/products?searchCriteria[pageSize]=N`
- `GET /rest/V1/products/{sku}`, `/rest/V1/orders`, `/rest/V1/orders/{id}`
- `GET /rest/V1/customers/search`, `/rest/V1/customers/{id}`
- `GET /rest/V1/store/storeConfigs`

## 2. Files

| File | Role |
|---|---|
| `brain/magento_integration.py` | native REST client (14 functions, token cache) |
| `brain/tool_registry.py` | 13 `magento_*` tools (lazy) |
| `tests/test_magento_real.py` | 6 offline tests |
| `docs/REAL_INTEGRATION_372_MAGENTO.md` | ye doc |

## 3. Safety

- **Sandbox default:** `MAGENTO_ENV` unset → `sandbox`.
- **Production gate:** `MAGENTO_ENV=production` + `MAGENTO_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `MAGENTO_ALLOW_WRITE=1` (PUT/POST).
- Credentials env se: `MAGENTO_BASE_URL`, `MAGENTO_ACCESS_TOKEN` ya
  `MAGENTO_ADMIN_USERNAME` + `MAGENTO_ADMIN_PASSWORD`; never logged.
- Token memory-cached (~1h).

## 4. Verification

```
python -m unittest discover -s tests -p "test_magento_real.py" -v
-> Ran 6 tests ... OK (0.7s)
```

## 5. Limits (honest)

1. Live calls ke liye Magento 2 store base URL + integration token/admin creds chahiye.
2. Magento 2 REST searchCriteria ko brackets ke sath URL-encode kiya gaya hai
   (httpx urlencode); complex filters abhi pass-through nahi.
3. Sirf core catalog/orders/customers wrap kiye; quote/shipment/invoice flows nahi.
