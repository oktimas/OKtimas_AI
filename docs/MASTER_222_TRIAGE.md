# 🗺️ MASTER-222 TRIAGE — Wave-6 Master Plan (2026-11-12)

**222 repos** Hassan ne diye. Triage: pehle integrated / naya / skip.
Har naye repo ka 9-step process (ek-ek kar ke, MASTER PROMPT §5).

## ALREADY INTEGRATED ✅ (dedupe — reuse, kuch naya nahi) — 18
langchain, langgraph, crewAI(bridge), autogen, openai-agents, mcp/servers,
mcp/python-sdk, anthropic-cookbook, browser-use, E2B, AutoGPT(pattern),
semantic-kernel, llama_index, haystack, ollama, chroma, qdrant, milvus(+lite)

## DEFERRED-PREVIOUSLY (documented, status re-check) — 6
OpenHands, SWE-agent (standalone/unix), rasa (heavy), pgvector (adapter
ready!), mem0 (ab integrate — light), dify (heavy app)

## 🆕 NAYE — INTEGRATION WAVES (category clusters, har wave 8-15 repos)

### Wave-6A: Coding Agents (5)
smolagents (HF, MIT, light!), aider, cline, continue, claude-code

### Wave-6B: Frontend Web (12)
react, next.js, vue/core, svelte, tailwindcss, shadcn-ui, express, nest,
django ✅py, fastapi ✅py, laravel, developer-roadmap(ref)

### Wave-6C: Learning + Knowledge (7)
freeCodeCamp, 50projects50days, system-design-primer, java-design-patterns,
python-patterns, coding-interview-university, free-programming-books

### Wave-6D: Mobile (6)
flutter, react-native, expo, compose-samples, compose-multiplatform,
fastlane (+awesome lists ref)

### Wave-6E: Languages & Algorithms (8)
cpython(ref), go(ref), rust, rustlings, learn-go-with-tests,
CppCoreGuidelines, TheAlgorithms/Python, awesome-python/go/rust(ref×3)

### Wave-6F: WordPress/Shopify E-comm (9)
WordPress, gutenberg, WooCommerce, WP-standards, sage, Shopify dawn/cli/
hydrogen/theme-tools

### Wave-6G: Game Dev (8)
godot, UnityCsReference(ref), ECS-samples, ml-agents, UnrealEngine(heavy),
ActionRoguelike, Mirror, bevy (+libgdx, awesome-unity, magictools ref)

### Wave-6H: Web3/Blockchain (15)
solidity, foundry, hardhat, OpenZeppelin, slither, echidna,
building-secure-contracts, best-practices, ethers.js, viem, scaffold-eth-2,
Uniswap-v3-core, solmate, solady, chainlink (+anchor, DeFiHackLabs,
foundry-course)

### Wave-6I: DevOps/Infra (17)
moby(docker), kubernetes, helm, terraform, ansible, argo-cd, jenkins,
starter-workflows, prometheus, grafana, otel-collector, trivy, aws-cli,
aws-cdk, azure-cli, microservices-demo (+devops-exercises,
90DaysOfDevOps, k8s-hard-way ref)

### Wave-6J: API & Automation (12)
OpenAPI-spec, swagger-ui, graphql-js, apollo-server, hasura, grpc, trpc,
kong, celery ✅py, n8n, activepieces, windmill (+public-apis,
api-guidelines ref)

### Wave-6K: AI Builders + LLM Infra (8)
botpress, Flowise, langflow, open-webui, vllm(heavy-GPU defer?),
mem0, pgvector-activate, RAG_Techniques + GenAI_Agents (NirDiamant —
patterns, MIT)

### Wave-6L: Testing & QA (12)
playwright, selenium, cypress, webdriverio, appium, jest, vitest,
pytest ✅already, react-testing-library, robotframework, k6, jmeter,
locust, zaproxy, allure (+js-testing-best-practices ref), sonarqube

### Wave-6M: Low-code/BaaS (10)
appsmith, ToolJet, budibase, NocoDB, directus, strapi, supabase,
pocketbase, GrapesJS, refine

### Wave-6N: Databases & Tools (12)
postgres, mysql, mongo, redis, ClickHouse, cockroach, timescaledb, citus,
vitess, prisma, drizzle, sqlalchemy ✅py (+flyway, liquibase, pgbackrest,
pgbouncer, pghero, dbeaver, pgadmin, pgcli — client tools note)

### Wave-6O: IoT/Embedded/Home (18)
arduino, esp-idf, arduino-esp32, micropython, circuitpython, FreeRTOS,
zephyr, mbed-os, RIOT, pico-sdk, platformio, mosquitto, paho-mqtt ✅py,
emqx, esphome, home-assistant, Tasmota, thingsboard (+embassy, tinygo,
awesome-embedded-rust)

**TOTALS: 18 already + 6 re-check + 155 naye (14 waves)**

## Mission-meter note
222 repos → in se OKTIMAS "har field ka professional" banega: coding
agents, web/mobile/game dev, blockchain, devops, testing, databases, IoT.

## Rules (Hassan-approved, har wave pe)
- License pehle (GPL/AGPL → skill/ref-only ya skip-note)
- RAM 8GB: heavy servers → pattern-ref only
- Har repo: analyze→safety→decide→integrate→verify→report
- Tests pehle/baad; CHANGELOG update har wave
