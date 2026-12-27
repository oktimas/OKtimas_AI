"""API Kit — postman/insomnia/bruno/openapi-patterns.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'openapi': {'install': 'swagger editor', 'run': 'n/a', 'best': ['spec-first design', 'schema reuse $ref', 'examples for docs']}, 'bruno': {'install': 'npm i -g @usebruno/cli', 'run': 'bru run', 'best': ['git-friendly .bru files', 'local-first collections']}, 'postman': {'install': 'app', 'run': 'n/a', 'best': ['environments for dev/prod', 'collection runner + tests']}}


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
