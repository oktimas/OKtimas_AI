# Real Integration #371 — BigCommerce

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Official SDK:** https://github.com/bigcommerce/bigcommerce-api-python (MIT)
**Package:** `bigcommerce==0.23.4` (PyPI)

---

## 1. Sach / reality check

Official BigCommerce Python SDK mila (MIT). Usage (verified locally):

```python
from bigcommerce.api import BigcommerceApi
api = BigcommerceApi(client_id=..., store_hash=..., access_token=...)
api.Products.all(limit=50, page=1) / api.Products.get(id)
api.Orders.all() / api.Customers.all() / api.Brands.all() / api.Categories.all()
```

## 2. Files

| File | Role |
|---|---|
| `brain/bigcommerce_integration.py` | SDK wrapper (13 functions) |
| `brain/tool_registry.py` | 12 `bigcommerce_*` tools (lazy) |
| `tests/test_bigcommerce_real.py` | 6 offline tests |
| `requirements.txt` | `bigcommerce==0.23.4` |
| `docs/REAL_INTEGRATION_371_BIGCOMMERCE.md` | ye doc |

## 3. Capabilities

| Tool | SDK call |
|---|---|
| `bigcommerce_status` / `bigcommerce_config_summary` | self-check |
| `bigcommerce_list_products` / `bigcommerce_get_product` | products |
| `bigcommerce_list_orders` / `bigcommerce_get_order` | orders |
| `bigcommerce_list_customers` / `bigcommerce_get_customer` | customers |
| `bigcommerce_list_brands` / `bigcommerce_list_categories` | catalog |
| `bigcommerce_create_product` / `bigcommerce_update_order` | writes (gated) |

## 4. Safety

- **Sandbox default:** `BIGCOMMERCE_ENV` unset → `sandbox` (dev store).
- **Production gate:** `BIGCOMMERCE_ENV=production` + `BIGCOMMERCE_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `BIGCOMMERCE_ALLOW_WRITE=1`.
- Secrets env se: `BIGCOMMERCE_STORE_HASH`, `BIGCOMMERCE_CLIENT_ID`,
  `BIGCOMMERCE_ACCESS_TOKEN`; never logged.
- Tests offline.

## 5. Verification

```
python -m unittest discover -s tests -p "test_bigcommerce_real.py" -v
-> Ran 6 tests ... OK (1.0s)
```

## 6. Limits (honest)

1. Live calls ke liye BigCommerce store hash + API account credentials chahiye.
2. SDK purana hai (0.23.x); BigCommerce v3 APIs ke liye kuch endpoints alag ho sakte hain.
3. Sirf core resources wrap kiye; storefront/cart operations nahi.
