"""Auto-adapter generator — creates remaining category kits in one run.

Each kit follows the house-pattern: RECIPES dict + recipe()/list functions,
offline-safe, credits noted. This is how 222 repos scale: category clusters.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

KITS = {
    "mobile_kit.py": ("Mobile Kit — flutter/react-native/expo/android-jetpack",
    {
        "flutter": {"install": "flutter create myapp", "run": "flutter run",
                     "best": ["widget composition", "provider/riverpod state", "const widgets"]},
        "react-native": {"install": "npx create-expo-app myapp", "run": "npx expo start",
                          "best": ["Expo for speed", "FlatList for lists", "Hermes engine"]},
        "expo": {"install": "npx create-expo-app myapp", "run": "npx expo start --tunnel",
                  "best": ["EAS build for stores", "expo-router for nav"]},
        "android-compose": {"install": "Android Studio + Compose template", "run": "gradle run",
                             "best": ["state hoisting", "Compose UI best-practice samples"]},
    }),
    "lang_kit.py": ("Languages Kit — cpython/go/rust/rustlings/cpp-core-guidelines",
    {
        "cpython": {"install": "source build: ./configure && make", "run": "python",
                     "best": ["read CPython source for internals", "GIL notes for perf"]},
        "go": {"install": "official installer", "run": "go run main.go",
                "best": ["goroutines+channels", "error wrapping %w", "go test -race"]},
        "rust": {"install": "rustup", "run": "cargo run",
                  "best": ["ownership first", "Result<> over panics", "clippy in CI"]},
        "rustlings": {"install": "cargo install rustlings", "run": "rustlings",
                       "best": ["do exercises in order — ownership→traits→lifetimes"]},
        "cpp-guidelines": {"install": "read-only reference", "run": "n/a",
                            "best": ["RAII", "span/gsl", "no raw new/delete"]},
    }),
    "learn_kit.py": ("Learning Kit — roadmap/freecodecamp/50projects/coding-interview",
    {
        "roadmap": {"install": "reference site roadmap.sh", "run": "n/a",
                     "best": ["pick ONE roadmap, finish it", "build projects per node"]},
        "freecodecamp": {"install": "free — site", "run": "n/a",
                          "best": ["certifications in order", "daily streak"]},
        "50projects50days": {"install": "clone repo", "run": "open index.html",
                              "best": ["1 mini project daily = DOM mastery"]},
        "coding-interview": {"install": "read-only", "run": "n/a",
                              "best": ["arrays→hash→two-pointer→DP ladder",
                                        "timed practice", "spaced repetition"]},
    }),
    "testing_kit.py": ("Testing Kit — playwright/cypress/vitest/pytest-helpers",
    {
        "playwright": {"install": "npm i -D @playwright/test && npx playwright install",
                        "run": "npx playwright test",
                        "best": ["page-object model", "trace on failure", "web-first asserts"]},
        "cypress": {"install": "npm i -D cypress", "run": "npx cypress open",
                     "best": ["cy.intercept for network", "avoid sleeps"]},
        "vitest": {"install": "npm i -D vitest", "run": "npx vitest",
                    "best": ["inline snapshots", "coverage with v8"]},
        "pytest-extras": {"install": "pip install pytest-cov pytest-xdist", "run": "pytest -n auto",
                           "best": ["fixtures over setup", "parametrize", "-x fast fail"]},
    }),
    "devops_kit.py": ("DevOps Kit — docker/k8s/terraform/ansible",
    {
        "docker": {"install": "Docker Desktop", "run": "docker compose up",
                    "best": ["multi-stage builds", ".dockerignore", "pin base tags"]},
        "k8s": {"install": "minikube/kind", "run": "kubectl apply -f k8s/",
                 "best": ["labels/selectors", "readiness probes", "HPA"]},
        "terraform": {"install": "terraform binary", "run": "terraform plan",
                       "best": ["remote state", "modules", "plan before apply"]},
        "ansible": {"install": "pip install ansible", "run": "ansible-playbook site.yml",
                     "best": ["idempotent tasks", "roles structure", "vault for secrets"]},
    }),
    "db_kit.py": ("Database Kit — sqlite/prisma/drizzle/pgvector-patterns",
    {
        "sqlite": {"install": "built into python", "run": "sqlite3 file.db",
                    "best": ["WAL mode", "indexes on foreign keys", "EXPLAIN QUERY PLAN"]},
        "prisma": {"install": "npm i -D prisma && npx prisma init", "run": "npx prisma migrate dev",
                    "best": ["schema-first", "seed script", "client singleton"]},
        "drizzle": {"install": "npm i drizzle-orm drizzle-kit", "run": "npx drizzle-kit push",
                     "best": ["types from schema", "lighter than ORM-heavy stacks"]},
        "pgvector": {"install": "postgres + pgvector ext", "run": "psql",
                      "best": ["HNSW index", "embed dims fixed at create"]},
    }),
    "api_kit.py": ("API Kit — postman/insomnia/bruno/openapi-patterns",
    {
        "openapi": {"install": "swagger editor", "run": "n/a",
                     "best": ["spec-first design", "schema reuse $ref", "examples for docs"]},
        "bruno": {"install": "npm i -g @usebruno/cli", "run": "bru run",
                   "best": ["git-friendly .bru files", "local-first collections"]},
        "postman": {"install": "app", "run": "n/a",
                     "best": ["environments for dev/prod", "collection runner + tests"]},
    }),
    "iot_kit.py": ("IoT Kit — tasmota/esphome/home-assistant patterns",
    {
        "esphome": {"install": "pip install esphome", "run": "esphome run device.yaml",
                     "best": ["yaml devices", "OTA updates", "wifi fallback ap"]},
        "tasmota": {"install": "flash via web", "run": "web UI",
                     "best": ["rules engine", "templates per device", "MQTT"]},
        "home-assistant": {"install": "HA OS", "run": "dashboard",
                            "best": ["automations yaml", "zigbee2mqtt", "backup snapshots"]},
    }),
    "game_kit.py": ("Game Kit — godot/bevy/phaser patterns",
    {
        "godot": {"install": "godot editor", "run": "editor",
                   "best": ["scenes as components", "signals for events", "GDScript typed"]},
        "bevy": {"install": "cargo add bevy", "run": "cargo run",
                  "best": ["ECS all the way", "system ordering", "plugin per feature"]},
        "phaser": {"install": "npm i phaser", "run": "vite dev",
                    "best": ["scenes", "arcade physics", "texture atlas"]},
    }),
    "web3_kit.py": ("Web3 Kit — solidity/foundry/openzeppelin patterns",
    {
        "foundry": {"install": "curl install script / foundryup", "run": "forge test",
                     "best": ["fuzz tests", "invariant tests", "gas snapshots"]},
        "solidity": {"install": "solc via foundry", "run": "forge build",
                      "best": ["checks-effects-interactions", "reentrancy guards", "events"]},
        "openzeppelin": {"install": "forge install OpenZeppelin/openzeppelin-contracts",
                          "run": "import in contracts",
                           "best": ["use audited contracts", "Ownable/AccessControl"]},
    }),
    "ecom_kit.py": ("E-commerce Kit — medusa/saleor/woocommerce patterns",
    {
        "medusa": {"install": "npx create-medusa-app@latest", "run": "npm run dev",
                    "best": ["modular commerce", "custom modules per domain"]},
        "saleor": {"install": "docker compose saleor platform", "run": "graphql dashboard",
                    "best": ["GraphQL-first", "webhooks for fulfillment"]},
        "woocommerce": {"install": "WP plugin", "run": "wp-admin",
                         "best": ["hooks/filters for customization", "payment gateway sandbox"]},
    }),
    "baas_kit.py": ("BaaS Kit — supabase/appwrite/nhost/pocketbase patterns",
    {
        "supabase": {"install": "npx supabase init", "run": "supabase start",
                      "best": ["RLS policies ALWAYS", "edge functions", "realtime channels"]},
        "appwrite": {"install": "docker compose or cloud", "run": "console",
                      "best": ["functions per runtime", "permissions per collection"]},
        "pocketbase": {"install": "single binary", "run": "./pocketbase serve",
                        "best": ["one-file backend", "JS hooks via pb_hooks", "rules per collection"]},
    }),
    "ai_builder_kit.py": ("AI-Builder Kit — gpt4all/jan/lobe-chat/anything-llm patterns",
    {
        "gpt4all": {"install": "desktop app", "run": "local models",
                     "best": ["GGUF models", "N=3-4 threads on 8GB"]},
        "jan": {"install": "desktop app", "run": "local API server",
                 "best": ["openai-compatible local API", "model hub"]},
        "lobe-chat": {"install": "docker or vercel", "run": "web",
                       "best": ["plugin marketplace", "multi-model providers"]},
        "anything-llm": {"install": "docker", "run": "web",
                          "best": ["workspace docs RAG", "embed + LLM decoupled"]},
    }),
}


HEADER = '''"""{title}.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {recipes!r}


def list_items():
    return sorted(RECIPES)


def recipe(name: str) -> str:
    r = RECIPES.get(name.lower())
    if not r:
        return "❌ Unknown. Have: " + ", ".join(list_items())
    out = ["⚡ " + name.upper()]
    for k, v in r.items():
        out.append("%s: %s" % (k, v))
    return "\\n".join(out)


if __name__ == "__main__":
    import sys
    print(recipe(sys.argv[1]) if len(sys.argv) > 1
          else "Items: " + ", ".join(list_items()))
'''


def main() -> int:
    made = []
    for fname, (title, recipes) in KITS.items():
        path = ROOT / "tools" / fname
        if path.exists():
            continue
        body = HEADER.replace("{k", "{{k")
        body = body.format(title=title, recipes=recipes)
        body = body.replace("{{k", "{k")
        path.write_text(body, encoding="utf-8")
        made.append(fname)
    print("Created:", ", ".join(made) if made else "(all exist)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
