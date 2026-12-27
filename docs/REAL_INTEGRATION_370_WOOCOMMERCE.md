# Real Integration #370 — WooCommerce (wc/v3)

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Official repo:** https://github.com/woocommerce/wc-api-python (MIT)
**Package:** `woocommerce==3.0.0` (PyPI)

---

## 1. Sach / reality check

Row ka URL `woocommerce/woocommerce-python` 404 hai. Official WooCommerce org
mein `woocommerce/wc-api-python` (MIT) mila — PyPI package `woocommerce`.
Usage (verified locally):

```python
from woocommerce import API
api = API(url="https://store.example", consumer_key="ck_...",
          consumer_secret="cs_...", version="wc/v3", timeout=30)
api.get("products", params={"per_page": 20})
api.post("products", data={...})
```

## 2. Files

| File | Role |
|---|---|
| `brain/woocommerce_integration.py` | SDK wrapper (13 functions) |
| `brain/tool_registry.py` | 12 `woocommerce_*` tools (lazy) |
| `tests/test_woocommerce_real.py` | 6 offline tests |
| `requirements.txt` | `woocommerce==3.0.0` |
| `docs/REAL_INTEGRATION_370_WOOCOMMERCE.md` | ye doc |

## 3. Capabilities

| Tool | Endpoint |
|---|---|
| `woocommerce_status` / `woocommerce_config_summary` | self-check |
| `woocommerce_list_products` / `woocommerce_get_product` | products |
| `woocommerce_list_orders` / `woocommerce_get_order` | orders |
| `woocommerce_list_customers` / `woocommerce_get_customer` | customers |
| `woocommerce_list_categories` | product categories |
| `woocommerce_create_product` / `woocommerce_update_product` / `woocommerce_update_order` | writes (gated) |

## 4. Safety

- **Sandbox default:** `WOOCOMMERCE_ENV` unset → `sandbox`.
- **Production gate:** `WOOCOMMERCE_ENV=production` + `WOOCOMMERCE_ALLOW_LIVE=1` (Tier 3).
- **Write gate:** `WOOCOMMERCE_ALLOW_WRITE=1`.
- Secrets env se: `WOOCOMMERCE_URL`, `WOOCOMMERCE_CONSUMER_KEY`,
  `WOOCOMMERCE_CONSUMER_SECRET`; never logged.
- Tests offline (client construction + gates only).

## 5. Verification

```
python -m unittest discover -s tests -p "test_woocommerce_real.py" -v
-> Ran 6 tests ... OK (0.5s)
```

## 6. Limits (honest)

1. Live store ke liye WordPress/WooCommerce site + REST API keys chahiye (is env mein nahi).
2. WooCommerce REST keys permissions par depend karta hai (read-only vs write);
   write gate ke bawajood key ki permission zaroori hai.
3. Sirf core resources (products/orders/customers/categories) wrap kiye.
