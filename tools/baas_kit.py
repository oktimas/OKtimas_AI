"""BaaS Kit — supabase/appwrite/nhost/pocketbase patterns.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'supabase': {'install': 'npx supabase init', 'run': 'supabase start', 'best': ['RLS policies ALWAYS', 'edge functions', 'realtime channels']}, 'appwrite': {'install': 'docker compose or cloud', 'run': 'console', 'best': ['functions per runtime', 'permissions per collection']}, 'pocketbase': {'install': 'single binary', 'run': './pocketbase serve', 'best': ['one-file backend', 'JS hooks via pb_hooks', 'rules per collection']}}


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
