# Real Integration #369 — Shopify (Admin API)

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Official SDK:** https://github.com/Shopify/shopify_python_api (MIT; archived upstream)
**Package:** `ShopifyAPI==12.7.0` (PyPI, imports as `shopify`)

---

## 1. Sach / reality check

Official Shopify Python SDK PyPI par `ShopifyAPI` ke naam se milta hai (repo
upstream archived hai lekin package published hai). Usage (verified locally):

```python
import shopify
session = shopify.Session(shop_url, api_version, access_token)
shopify.ShopifyResource.activate_session(session)
shopify.Customer.find() / Product.find() / Order.find() / Shop.current()
shopify.ShopifyResource.clear_session()
```

## 2. Files

| File | Role |
|---|---|
| `brain/shopify_integration.py` | SDK wrapper (10 functions, locked session) |
| `brain/tool_registry.py` | 10 `shopify_*` tools (lazy) |
| `tests/test_shopify_real.py` | 5 offline tests |
| `requirements.txt` | `ShopifyAPI==12.7.0` |
| `docs/REAL_INTEGRATION_369_SHOPIFY.md` | ye doc |

## 3. Capabilities

| Tool | SDK call |
|---|---|
| `shopify_status` / `shopify_config_summary` | self-check |
| `shopify_get_shop` | `Shop.current()` |
| `shopify_list_customers` / `shopify_get_customer` | `Customer.find` |
| `shopify_list_products` / `shopify_get_product` | `Product.find` |
| `shopify_list_orders` / `shopify_get_order` | `Order.find` |
| `shopify_list_locations` | `Location.find()` |

## 4. Safety

- **Sandbox default:** `SHOPIFY_ENV` unset → `sandbox` (dev store).
- **Production gate:** `SHOPIFY_ENV=production` + `SHOPIFY_ALLOW_LIVE=1` (Tier 3).
- Session activation lock ke andar hoti hai aur `finally` mein clear hoti hai.
- Secrets env se: `SHOPIFY_SHOP_URL`, `SHOPIFY_ACCESS_TOKEN`,
  `SHOPIFY_API_VERSION` (default `2024-10`); never logged.
- Tests offline: session builder + gates.

## 5. Verification

```
python -m unittest discover -s tests -p "test_shopify_real.py" -v
-> Ran 5 tests ... OK (0.6s)
```

## 6. Limits (honest)

1. Upstream repo archived hai — SDK abhi PyPI par hai; future me Shopify GraphQL
   Admin API recommended hai (migration note).
2. Live calls ke liye store + admin access token chahiye (is env mein nahi).
3. Sirf read helpers implement kiye; write (product/order create/update) abhi nahi.
