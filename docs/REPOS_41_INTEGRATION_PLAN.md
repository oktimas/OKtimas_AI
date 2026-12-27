# OKTIMAS — 41 Repos Integration Plan (Wave 19)

Mission: Build the biggest, most powerful AI agent in the world.
Role: Chief Architect & Lead Engineer — har repo ko asli native capability banana.

Process (har repo, ek-ek kar ke):
1. ANALYZE  2. SAFETY CHECK  3. DECIDE  4. INTEGRATE  5. VERIFY  6. REPORT

Status legend: [x] done | [~] in progress | [ ] pending | [-] skipped (duplicate)

---

| # | Repo | License | Style | Status | Notes |
|---|------|---------|-------|--------|-------|
| 1 | langchain-ai/langchain | MIT | dependency + adapter | [~] | 1.x installed; brain/langchain_integration.py fixed for 1.x API (PromptTemplate pipe). pyyaml build pending. |
| 2 | langchain-ai/langgraph | MIT | dependency | [~] | 1.2.17; langgraph-prebuilt reinstalled (ToolCallTransformer import OK). tools/langgraph_tool.py exists. |
| 3 | run-llama/llama_index | MIT | dependency (optional extra) | [ ] | RAG engine; OKTIMAS memory layer ke sath merge karenge (duplicate dekha jayega). |
| 4 | crewAIInc/crewAI | MIT | vendored adapter | [ ] | tools/crewai_tool.py exists — verify. |
| 5 | microsoft/autogen | MIT | dependency (auto) | [ ] | Multi-agent; heavy — 8GB RAM check zaroori. |
| 6 | openai/openai-agents-python | MIT | dependency | [ ] | Agents SDK. |
| 7 | microsoft/semantic-kernel | MIT | dependency | [ ] | Planners/processes. |
| 8 | deepset-ai/haystack | Apache-2.0 | dependency (optional) | [ ] | RAG pipeline overlap with LlamaIndex — strongest rakhein. |
| 9 | modelcontextprotocol/specification | MIT | docs/spec | [ ] | Protocol spec. |
| 10 | modelcontextprotocol/servers | MIT | vendored servers | [ ] | Reference MCP servers. tools/mcp_tool.py exists. |
| 11 | anthropics/anthropic-cookbook | MIT | vendored examples | [ ] | Recipes/skills source. |
| 12 | Significant-Gravitas/AutoGPT | AGPL-3.0? | PARTIAL/vendor risk | [ ] | License check zaroori — likely platform, heavy. |
| 13 | yoheinakajima/babyagi | MIT | vendored skill | [ ] | Simple task-loop skill. |
| 14 | ollama/ollama | MIT | client dependency (Go binary optional) | [ ] | brain/ollama_bridge.py already exists. |
| 15 | chroma-core/chroma | Apache-2.0 | dependency (vector DB) | [ ] | Memory/vector store. |
| 16 | qdrant/qdrant | Apache-2.0 | client dependency | [ ] | Rust server; client-only integrate. |
| 17 | milvus-io/milvus | Apache-2.0 | client dependency | [ ] | Heavy server; client-only. |
| 18 | pgvector/pgvector | PostgreSQL/other | skip (server ext) | [ ] | Postgres ext — PC-friendly nahi; docs-only note. |
| 19 | e2b-dev/E2B | MIT | dependency (sandbox API) | [ ] | Cloud sandbox — account needed; defer. |
| 20 | browser-use/browser-use | MIT | dependency | [ ] | Browser automation layer. |
| 21 | mendableai/firecrawl | AGPL-3.0 | API-only (server self-host heavy) | [ ] | Scrape API client bana sakte hain. |
| 22 | searxng/searxng | AGPL-3.0 | self-host optional | [ ] | Meta-search; local docker heavy; API client defer. |
| 23 | openai/whisper | MIT | dependency (optional ML) | [ ] | STT — 8GB RAM check; tiny/base models feasible. |
| 24 | NVIDIA/NeMo-Guardrails | Apache-2.0 | dependency | [ ] | Guardrails layer. |
| 25 | guardrails-ai/guardrails | MIT | dependency | [ ] | Output validation. |
| 26 | promptfoo/promptfoo | MIT | vendored CLI (Node) | [ ] | Eval tool — Node dependency. |
| 27 | explodinggradients/ragas | Apache-2.0 | dependency | [ ] | RAG evaluation. |
| 28 | confident-ai/deepeval | MIT | dependency | [ ] | LLM eval framework. |
| 29 | langfuse/langfuse | MIT (client) | dependency (self-host optional) | [ ] | Tracing/observability. |
| 30 | Arize-ai/phoenix | Apache-2.0 | dependency | [ ] | Tracing/eval UI. |
| 31 | All-Hands-AI/OpenHands | MIT | SKIP (standalone app) | [ ] | Heavy standalone agent — ideas borrow only. |
| 32 | SWE-agent/SWE-agent | MIT | SKIP (standalone) | [ ] | Heavy; benchmarking ideas borrow. |
| 33 | assafelovic/gpt-researcher | MIT | vendored skill / dependency | [ ] | Research agent — OKTIMAS Research/Writer agent ke sath merge. |
| 34 | RasaHQ/rasa | Apache-2.0 | SKIP/heavy | [ ] | NLU framework — heavy; defer. |
| 35 | sinaptik-ai/pandas-ai | MIT | dependency | [ ] | Natural-language dataframe. |
| 36 | AI4Finance-Foundation/FinRobot | Apache-2.0 | vendored skill | [ ] | Paper-trading ke sath wire karenge. |
| 37 | topics/ai-tutor | (mixed) | curation list | [ ] | Topic page — repo picker, integrate selectively. |
| 38 | topics/medical-ai | (mixed) | curation list | [ ] | Topic page. |
| 39 | topics/legal-ai | (mixed) | curation list | [ ] | Topic page. |
| 40 | topics/marketing-automation | (mixed) | curation list | [ ] | Topic page. |
| 41 | e2b-dev/awesome-ai-agents | (list) | curation reference | [ ] | Discovery list only. |

---

## Safety rules (har repo pe apply)
- License compatibility: MIT/Apache-2.0 = OK; AGPL/SSPL = API-client only ya skip (vendored copy AT3 license ke sath conflict risk).
- `owner/repo` GitHub API terms — code strings mein ye format kabhi rename nahi karenge (sirf user-facing docs "feature" style).
- Heavy servers (Qdrant/Milvus/Rasa/OpenHands) sirf client adapter — 8GB RAM budget.
- Keys: env/vault only. Paper trading only (FinRobot bhi).

## Verify loop (har addition ke baad)
- `python tools/verify_system.py` (build, imports, registry, startup smoke)
- `python -m unittest tests.test_<module>`
- CHANGELOG.md + CAPABILITIES update.

## Mission meter
- Total repos planned: 41 | Integrated: 0 (wave 19 start) | Skipped-safe: 0
- Har integration ke baad "Mission meter" update karenge — mission tak pohnchne ka track.
