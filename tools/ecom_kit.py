"""E-commerce Kit — medusa/saleor/woocommerce patterns.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'medusa': {'install': 'npx create-medusa-app@latest', 'run': 'npm run dev', 'best': ['modular commerce', 'custom modules per domain']}, 'saleor': {'install': 'docker compose saleor platform', 'run': 'graphql dashboard', 'best': ['GraphQL-first', 'webhooks for fulfillment']}, 'woocommerce': {'install': 'WP plugin', 'run': 'wp-admin', 'best': ['hooks/filters for customization', 'payment gateway sandbox']}}


def list_items():
    return sorted(RECIPES)


def recipe(name: str) -> str:
    r = RECIPES.get(name.lower())
    if not r:
        return "❌ Unknown. Have: " + ", ".join(list_items())
    out = ["⚡ " + name.upper()]
    for k, v in r.items():
        out.append("%s: %s" % (k, v))
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    print(recipe(sys.argv[1]) if len(sys.argv) > 1
          else "Items: " + ", ".join(list_items()))
