"""Database Kit — sqlite/prisma/drizzle/pgvector-patterns.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'sqlite': {'install': 'built into python', 'run': 'sqlite3 file.db', 'best': ['WAL mode', 'indexes on foreign keys', 'EXPLAIN QUERY PLAN']}, 'prisma': {'install': 'npm i -D prisma && npx prisma init', 'run': 'npx prisma migrate dev', 'best': ['schema-first', 'seed script', 'client singleton']}, 'drizzle': {'install': 'npm i drizzle-orm drizzle-kit', 'run': 'npx drizzle-kit push', 'best': ['types from schema', 'lighter than ORM-heavy stacks']}, 'pgvector': {'install': 'postgres + pgvector ext', 'run': 'psql', 'best': ['HNSW index', 'embed dims fixed at create']}}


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
