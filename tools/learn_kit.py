"""Learning Kit — roadmap/freecodecamp/50projects/coding-interview.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'roadmap': {'install': 'reference site roadmap.sh', 'run': 'n/a', 'best': ['pick ONE roadmap, finish it', 'build projects per node']}, 'freecodecamp': {'install': 'free — site', 'run': 'n/a', 'best': ['certifications in order', 'daily streak']}, '50projects50days': {'install': 'clone repo', 'run': 'open index.html', 'best': ['1 mini project daily = DOM mastery']}, 'coding-interview': {'install': 'read-only', 'run': 'n/a', 'best': ['arrays→hash→two-pointer→DP ladder', 'timed practice', 'spaced repetition']}}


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
