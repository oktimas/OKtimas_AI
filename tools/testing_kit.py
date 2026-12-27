"""Testing Kit — playwright/cypress/vitest/pytest-helpers.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'playwright': {'install': 'npm i -D @playwright/test && npx playwright install', 'run': 'npx playwright test', 'best': ['page-object model', 'trace on failure', 'web-first asserts']}, 'cypress': {'install': 'npm i -D cypress', 'run': 'npx cypress open', 'best': ['cy.intercept for network', 'avoid sleeps']}, 'vitest': {'install': 'npm i -D vitest', 'run': 'npx vitest', 'best': ['inline snapshots', 'coverage with v8']}, 'pytest-extras': {'install': 'pip install pytest-cov pytest-xdist', 'run': 'pytest -n auto', 'best': ['fixtures over setup', 'parametrize', '-x fast fail']}}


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
