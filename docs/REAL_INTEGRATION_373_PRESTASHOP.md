# Real Integration #373 — PrestaShop Web Service

**Date:** 2026-12-19 · **Status:** ✅ native REST client, tests green
**Licence:** clean-room native client (PrestaShop WS docs; no code copied)

---

## 1. Sach / reality check

Row #373 `prestashop/*` org hai. PyPI par `prestashop 0.1.8` (**GPL-3**) aur
`prestashop-webservice 0.3.1` (MIT, third-party) hain. GPL code copy nahi kiya
(OKTIMAS rule). PrestaShop ka official Web Service REST-style API hai:

- Base `{store_url}/api/`, HTTP Basic (username = API key, password blank)
- `?output_format=JSON` JSON response
- Resources: `/products`, `/orders`, `/customers`, `/categories` (+ `/{id}`)
- Writes: POST/PUT XML body (Web Service schema)

## 2. Files

| File | Role |
|---|---|
| `brain/prestashop_integration.py` | native WS client (12 functions) |
| `brain/tool_registry.py` | 12 `prestashop_*` tools (lazy) |
| `tests/test_prestashop_real.py` | 6 offline tests |
| `docs/REAL_INTEGRATION_373_PRESTASHOP.md` | ye doc |

## 3. Safety

- **Sandbox default:** `PRESTASHOP_ENV` unset → `sandbox`.
- **Production gate:** `PRESTASHOP_ENV=production` + `PRESTASHOP_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `PRESTASHOP_ALLOW_WRITE=1` (POST/PUT/DELETE).
- API key env se: `PRESTASHOP_BASE_URL`, `PRESTASHOP_API_KEY`; never logged.
- Writes XML body leti hain (PrestaShop schema) — koi silent JSON-to-XML guess nahi.

## 4. Verification

```
python -m unittest discover -s tests -p "test_prestashop_real.py" -v
-> Ran 6 tests ... OK (0.5s)
```

## 5. Limits (honest)

1. Live calls ke liye PrestaShop store URL + Web Service API key chahiye.
2. Writes ke liye sahi Web Service XML schema caller ko dena hai (module validate
   nahi karta — PrestaShop server karta hai).
3. GPL `prestashop` PyPI package integrate nahi kiya (license-safe clean-room).
