# Missing-link candidates — 2026-12-25

The 96 rows still `link_status: missing` after the live re-verify
(`docs/LINK_REVERIFY_2026-12-25.md`) were looked up by repository name on
GitHub to find rename / owner-transfer candidates.

- Tool: `scripts/find_missing_link_candidates.py` — GitHub Search API
  (`/search/repositories`, 10 req/min unauthenticated, quota-aware pacing),
  resumable cache `repo_sync/state/missing_link_search_cache.json`;
  every candidate HEAD-checked (`head_ok`), exact-name matches only.
- Artifact: `brain/data/missing_link_candidates_20261225.json`
  (96/96 names searched; 47 slugs have ≥1 exact-name candidate).
- **Candidates are hints only — nothing in the manifest was changed.**

## High-confidence (same project, renamed / transferred) — 15

| manifest slug (404) | candidate | stars | evidence |
|---|---|---|---|
| `quantumblacklabs/causalnex` | `mckinsey/causalnex` | 2489 | archived; "Python library … infer causation" |
| `autonoML/auton-survival` | `autonlab/auton-survival` | 372 | "Auton Survival — open source package …" |
| `SnafflerTeam/Snaffler` | `SnaffCon/Snaffler` | 3019 | "a tool for pentesters to help find delicious candy" |
| `loldrivers/loldrivers` | `magicsword-io/LOLDrivers` | 1901 | "Living Off The Land Drivers" |
| `cozo-org/cozo` | `cozodb/cozo` | 4163 | "transactional, relational-graph-vector database" |
| `project-flogo/flogo` | `TIBCOSoftware/flogo` | 2481 | "Project Flogo is an open source ecosystem …" |
| `listmonk/listmonk` | `knadh/listmonk` | 24838 | "self-hosted newsletter and mailing list manager" |
| `redis/redis-stack` | `redis-stack/redis-stack` | 240 | "Redis server with additional database capabilities" |
| `naskio/nestjs-typeorm-paginate` | `nestjsx/nestjs-typeorm-paginate` | 878 | same pagination package description |
| `adenvt/gronx` | `adhocore/gronx` | 516 | "Cron expression parser" (Go) |
| `meinheld/meinheld` | `mopemope/meinheld` | 1452 | "high performance asynchronous WSGI Web Server" |
| `mollie/mollie-api-go` | `VictorAvelar/mollie-api-go` | 91 | "Golang wrapper for Mollie's REST API" |
| `tiagopeixoto/graph-tool` | `antmd/graph-tool` | 115 | "graph-tool - Efficient network analysis" |
| `orcasecurity-research/AI-Goat` | `dhammon/ai-goat` | 381 | "vulnerable LLM CTF challenges" |
| `coleifer/django-huey` | `gaiacoop/django-huey` | 105 | "django integration for huey task queue" (fork-as-successor) |

## Low-confidence / likely collisions — 32

Common-name collisions or tiny fork snapshots, e.g. `passlib/passlib` →
`hlandau/passlib` (Go, unrelated), `vercel/og` → `logseq/og`,
`supabase/docs` → `github/docs`, `nestjs/apollo` → `apolloconfig/apollo`,
`vercel/postgres` → `postgres/postgres`, `nhost/dashboard` →
`kubernetes-retired/dashboard`, `tokio-rs/tokio-util` →
`murphsicles/tokio-util` ★1, several `-testing` / `-extra` slugs matched
unrelated repos. Full list with stars / language / description / fork flag in
the JSON artifact.

## Candidate lookup had no result (49 slugs)

No exact-name repository exists on GitHub today (e.g. `-extra`/`-testing`
synthetic suffixes from list 650F like `samber/lo-extra`, `tokio-rs/axum-extra`,
`kotio/ktor-client` — the upstream exists under its base repo name; slug repair
is a Hassan decision because slug == tool identity).
