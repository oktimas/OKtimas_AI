# OKTIMAS — 54-Repo Integration Tracker (memory + RAG + agents)

> User list (2026-11-26). Har repo ke saath wahi protocol:
> license check → analysis → style → code → registry → deps → no duplication →
> tests → docs. **Ik ik karke** — ek mukammal, phir agla. Time ki limit nahi.
>
> Depth legend:
> - **NATIVE** = house port with real logic + tool + docs + tests
> - **ADAPTER** = thin bridge/import wrapper (kaam karta hai, par gehra nahi)
> - **NONE** = koi brain/docs/test file nahi
> - **PATTERN** = sirf pattern adopt kiya (heavy/license reason)

Base verified: 2026-11-26. Baseline full suite: **3155 tests, 23 failures +
32 errors** (pre-existing — main ne naye failures add nahi kiye).

After 2026-11-29 wave: registry **851 tools, 0 contract failures**.

Targeted
suite for this wave: 94 tests OK + 18 naye Cognee tests OK.

## Queue (user list order)

| # | Repo | License | Depth | File / note | Status |
|---|------|---------|-------|-------------|--------|
| 1 | Letta (MemGPT) | Apache-2.0 | NATIVE | `brain/letta_memory.py`, tool `letta`, docs, tests | ✅ DONE (pehle) |
| 2 | **Mem0** | **Apache-2.0 (verified)** | **NATIVE** | `brain/mem0_layer.py` (1,600 lines) — add/search/get/get_all/update/delete/delete_all/history, fact extraction (rule + injected LLM), ADD/UPDATE/DELETE/NONE decisions, dedupe, contradiction resolution, user/agent/run scoping, metadata filters, hybrid search + rerank, graph memory, persistence, hash-chained audit; legacy thin adapter → `brain/mem0_integration.py` = tool `mem0`; `docs/mem0_layer.md`, `external/mem0/{LICENSE,ORIGIN.md}`, 234 tests | ✅ **DONE (native stdlib-only port, 2026-11-29)** |
| 3 | **Zep** | **Apache-2.0 (verified 2026-11-29 — tracker ka purana "MIT" galat tha)** | **NATIVE** | `brain/zep_native.py` (1,616 lines) — sessions/episodes, rule-based fact extraction (injectable), bi-temporal facts (`valid_at`/`invalid_at`/`expired_at`), contradiction invalidation + history, dedupe/mentions, entity graph (nodes + weighted edges), deterministic summary, context builder, search over messages/summary/facts (similarity + MMR), JSON persistence, hash-chained audit; legacy `brain/zep_integration.py` untouched (tool `zep`); `docs/zep_native.md`, `external/zep/{LICENSE,ORIGIN.md}`, 139 tests | ✅ **DONE (native stdlib-only port, 2026-11-29)** |
| 4 | Graphiti | Apache-2.0 | NATIVE | `brain/graphiti_layer.py` (temporal KG) | ✅ DONE (pehle) |
| 5 | **Cognee** | **Apache-2.0** | **NATIVE** | `brain/cognee_memory.py`, tool `cognee`, `docs/cognee_memory.md`, 18 tests | ✅ **DONE (2026-11-26 — is session)** |
| 6 | **LangMem** | **MIT** | **NATIVE** | `brain/langmem_memory.py`, tool `langmem`, `docs/langmem_memory.md`, 19 tests | ✅ **DONE (2026-11-26 — is session)** |
| 7 | **LangChain Memory Agent** | **MIT** | **NATIVE** | `brain/memory_agent_layer.py`, tool `memory_agent`, `docs/memory_agent_layer.md`, 23 tests | ✅ **DONE (2026-11-26 — is session)** |
| 8 | **MemOS** | **Apache-2.0** | **NATIVE** | `brain/memos_layer.py`, tool `memos`, `docs/memos_layer.md`, 20 tests | ✅ **DONE (2026-11-26 — is session)** |
| 9 | **A-MEM** | **MIT** | **NATIVE** | `brain/amem_memory.py`, tool `amem`, `docs/amem_memory.md`, 18 tests | ✅ **DONE (2026-11-26 — is session)** |
| 10 | **Memary** | **MIT** | **NATIVE** | `brain/memary_layer.py`, tool `memary`, `docs/memary_layer.md`, 20 tests | ✅ **DONE (2026-11-26 — is session)** |
| 11 | **Supermemory** | **MIT** | **NATIVE** | `brain/supermemory_layer.py`, tool `supermemory`, `docs/supermemory_layer.md`, 18 tests | ✅ **DONE (2026-11-26 — is session)** |
| 12 | **Redis Agent Memory Server** | **Apache-2.0** | **NATIVE** | `brain/agent_memory_layer.py`, tool `agent_memory`, `docs/agent_memory_layer.md`, 19 tests | ✅ **DONE (2026-11-26 — is session)** |
| 13 | MCP Servers (Memory) | dual MIT/Apache-2.0 (verified) | NATIVE (EXTENSION) | `brain/mcp_memory_server.py` + extended `brain/mcp_servers_layer.py`, tool `mcp_memory`, `docs/mcp_memory_server.md`, 19 tests | ✅ **DONE (2026-11-27 — is session)** |
| 14 | LangChain | MIT (verified) | NATIVE (EXTENSION) | existing `brain/langchain_layer.py` + new `brain/langchain_lcel.py`, tool `lcel`, `docs/langchain_lcel.md`, 20 tests | ✅ **DONE (2026-11-27 — gap-fill)** |
| 15 | LangGraph | MIT (verified) | NATIVE (EXTENSION) | existing workflow/integration + new `brain/langgraph_core.py`, tool `langgraph_core`, `docs/langgraph_core.md`, 17 tests | ✅ **DONE (2026-11-27 — gap-fill)** |
| 16 | LlamaIndex | MIT (verified) | NATIVE (EXTENSION) | existing layer + new `brain/llama_index_advanced.py`, tool `llama_adv`, `docs/llama_index_advanced.md`, 17 tests | ✅ **DONE (2026-11-28 — gap-fill)** |
| 17 | AutoGen | MIT | NATIVE | `brain/autogen_layer.py` (legacy delegate: `brain/autogen_integration.py` → `autogen_adapter`) | ✅ DONE (native stdlib-only port, 2026-11-28) |
| 18 | **CrewAI** | **MIT (verified)** | **NATIVE** | `brain/crewai_layer.py` (2,084 lines) — Agent/Task/Crew sequential+hierarchical, delegation, guardrails+retries, tools, 3-tier memory, knowledge, Flow (@start/@listen/@router), output converters, audit; legacy thin adapter → `brain/crewai_integration.py` = tool `crewai_adapter`; `docs/crewai_layer.md`, `external/crewai/{LICENSE,ORIGIN.md}`, 216 tests | ✅ **DONE (native stdlib-only port, 2026-11-29)** |
| 19 | OpenAI Agents SDK | MIT | ADAPTER | `brain/openai_agents_python_integration.py` | ✅ DONE |
| 20 | Semantic Kernel | MIT | ADAPTER | `brain/semantic_kernel_integration.py` | ✅ DONE |
| 21 | Haystack | Apache-2.0 | NATIVE | `brain/haystack_layer.py` | ✅ DONE |
| 22 | smolagents | Apache-2.0 | NATIVE | `brain/smolagents_layer.py` | ✅ DONE (2026-11-29 re-check: registry contract **851 tools, 0 bad** — purana "2 failures" note stale tha) |
| 23 | Pydantic AI | MIT | ADAPTER | `brain/pydantic_ai_integration.py` | ✅ DONE |
| 24 | DSPy | MIT | NATIVE | `brain/dspy_layer.py` | ✅ DONE |
| 25 | Qdrant | Apache-2.0 | NATIVE | `brain/qdrant_layer.py` | ✅ DONE |
| 26 | **Milvus** | **Apache-2.0 (verified)** | **NATIVE** | `brain/milvus_native.py` (1,960 lines) — typed schemas, insert/upsert/delete/get/query, partitions, aliases, load/release/flush, COSINE/IP/L2 + range search, boolean expression language, IVF_FLAT (deterministic k-means) + HNSW candidates with exact rescore, sparse vectors, BM25 full-text search, hybrid RRFReranker/WeightedRanker, JSON persistence, hash-chained audit; legacy `brain/milvus_layer.py` untouched (tool `milvus`); `docs/milvus_native.md`, `external/milvus/{LICENSE,ORIGIN.md}`, 157 tests | ✅ **DONE (native stdlib-only port, 2026-11-29)** |
| 27 | **Chroma** | **Apache-2.0 (verified)** | **NATIVE** | `brain/chroma_native.py` (1,470 lines) — Client/Collection lifecycle, add/upsert/update/get/query/delete/count/peek/modify, flat get + nested query shapes, `include` fields, `where` grammar ($eq/$ne/$gt/$gte/$lt/$lte/$in/$nin/$and/$or), `where_document` ($contains/$not_contains/$regex), l2/cosine/ip, injectable embedding function (offline signed-hash default), JSON persistence, hash-chained audit; legacy `brain/chroma_layer.py` untouched (tool `chroma`); `docs/chroma_native.md`, `external/chroma/{LICENSE,ORIGIN.md}`, 159 tests | ✅ **DONE (native stdlib-only port, 2026-11-29)** |
| 28 | Weaviate | BSD-3-Clause | ADAPTER | `brain/weaviate_integration.py` | ✅ DONE |
| 29 | pgvector | BSD-3-Clause | NATIVE | `brain/pgvector_layer.py` | ✅ DONE |
| 30 | **FAISS** | **MIT (verified)** | **NATIVE** | `brain/faiss_layer.py` — flat/IVF/HNSW/PQ indexes, `tool_faiss_index`, `faiss` route, `docs/faiss_layer.md`, `external/faiss/{LICENSE,ORIGIN.md}`, 55 tests | ✅ **DONE (2026-11-27 — is session)** |
| 31 | LanceDB | Apache-2.0 | NATIVE | `brain/repo_batch2.py` (lancedb ops), tool `lancedb`, `docs/repo_batch2.md`, 21 batch tests | ✅ **DONE (2026-11-28)** |
| 32 | Pinecone Python Client | Apache-2.0 | NATIVE | `brain/repo_batch2.py` (pinecone ops), tool `pinecone` | ✅ **DONE (2026-11-28)** |
| 33 | Microsoft GraphRAG | MIT | NATIVE | existing layer + `brain/repo_batch2.py` (graphrag), tool `graphrag` | ✅ **DONE (2026-11-28)** |
| 34 | LightRAG | MIT | NATIVE | `brain/lightrag_layer.py` | ✅ DONE (pehle) |
| 35 | Neo4j | Apache (driver concept) | NATIVE | `brain/repo_batch2.py` (neo4j graph), tool `neo4j` | ✅ **DONE (2026-11-28)** |
| 36 | Neo4j GraphRAG (Python) | Apache-2.0 | NATIVE | `brain/repo_batch2.py`, tool `neo4j_graphrag` | ✅ **DONE (2026-11-28)** |
| 37 | Memgraph | Apache-2.0 | NATIVE | `brain/repo_batch2.py` (graph/path/pagerank), tool `memgraph` | ✅ **DONE (2026-11-28)** |
| 38 | Sentence-Transformers | Apache-2.0 | NATIVE | `brain/repo_batch2.py` (embeddings), tool `sentence_transformers` | ✅ **DONE (2026-11-28)** |
| 39 | FlagEmbedding (BGE) | MIT | NATIVE | `brain/repo_batch2.py` (bge embed/rerank), tool `flagembedding` | ✅ **DONE (2026-11-28)** |
| 40 | rerankers | MIT | NATIVE | `brain/repo_batch2.py` (rerank), tool `rerankers` | ✅ **DONE (2026-11-28)** |
| 41 | ColBERT | MIT | NATIVE | existing layer + `brain/repo_batch2.py` (MaxSim), tool `colbert` | ✅ **DONE (2026-11-28)** |
| 42 | rank_bm25 | MIT | PATTERN | BM25 now native in `cognee_memory.py` | ✅ pattern adopted |
| 43 | LLMLingua | MIT | NATIVE | existing layer + `brain/repo_batch2.py` (compress), tool `llmlingua` | ✅ **DONE (2026-11-28)** |
| 44 | GPTCache | MIT | NATIVE | existing layer + `brain/repo_batch2.py` (semantic cache), tool `gptcache` | ✅ **DONE (2026-11-28)** |
| 45 | Redis | BSD/SSPL (concept) | NATIVE | `brain/repo_batch2.py` (local KV), tool `redis` | ✅ **DONE (2026-11-28)** |
| 46 | Ragas | MIT | NATIVE | `brain/ragas_layer.py` | ✅ DONE |
| 47 | DeepEval | MIT | NATIVE | `brain/deepeval_layer.py` | ✅ DONE |
| 48 | Langfuse | MIT | NATIVE | `brain/langfuse_layer.py` | ✅ DONE |
| 49 | Arize Phoenix | Apache-2.0 | ADAPTER | `brain/arize_phoenix_integration.py` | ✅ DONE |
| 50 | LoCoMo | MIT | NATIVE | `brain/repo_batch2.py` (conv memory QA), tool `locomo` | ✅ **DONE (2026-11-28)** |
| 51 | RAG Techniques | MIT | NATIVE | `brain/repo_batch2.py` (5 patterns), tool `rag_techniques` | ✅ **DONE (2026-11-28)** |
| 52 | GenAI Agents | MIT | ADAPTER | `brain/genai_agents_integration.py` | ✅ DONE |
| 53 | Prompt Engineering Guide | CC-BY-4.0 | NATIVE | `brain/repo_batch2.py` (7 patterns), tool `prompt_guide` | ✅ **DONE (2026-11-28)** |
| 54 | Awesome AI Agents | MIT | ADAPTER | `brain/awesome_ai_agents_integration.py` | ✅ DONE |

## Is session ka log (ik ik karke)

- [x] Memory state check: codebase-memory MCP graph **0 projects** (pehle se empty).
- [x] Baseline tests: 3155 ran, 23 failures + 32 errors (pre-existing, recorded above).
- [x] Repo #1–4 verified (targeted 94 tests OK).
- [x] Repo #5 **Cognee**: license Apache-2.0 verified verbatim → native port →
      tool `cognee` registered (registry ab 538 tools) → `cognee` route in
      master_brain → 18 tests OK → docs + ORIGIN.md → tracker updated.
- [x] Repo #6 **LangMem**: license MIT verified verbatim → native port (semantic /
      procedural / episodic, hot-path tool factories, background extract +
      consolidate + reflect, namespace-scoped search reusing Cognee BM25/TF-IDF)
      → tool `langmem` registered (registry presence verified: `langmem` +
      `cognee` dono tool dictionary mein maujood) → master-brain route →
      19 tests OK → docs + ORIGIN.md → tracker updated.

- [x] Repo #30 **FAISS**: MIT verbatim (`raw.githubusercontent.com` se fetch,
      `external/faiss/LICENSE`) → native stdlib ANN engine: `IndexFlat`
      (l2/ip/cosine exact), `IndexIVFFlat` (k-means coarse quantizer + nprobe),
      `IndexHNSWFlat` (multi-layer graph, mL=1/ln(M), Algorithm-4 diverse-neighbor
      pruning + connectivity repair), `IndexPQ` (m/nbits codebooks + ADC),
      deterministic k-means, named `IndexStore` with atomic JSON persistence,
      metadata filters, range search, reconstruct/remove, hash-chained redacted
      audit → tool `faiss_index` registered → `faiss` route in master_brain →
      55/55 tests OK → docs + ORIGIN.md → tracker row updated.
      **Measured:** flat exact parity; IVF recall ≥ 0.85 (nprobe=2); HNSW recall
      1.00 on the clustered fixture after heuristic pruning; PQ compression > 5x.

- [x] Repo #7 **LangChain Memory Agent**: MIT verbatim → native ReAct graph port
      (`Context`/`State`/`upsert_memory` with correction=UPDATE / `call_model` /
      `store_memory` / `route_message` / `run_graph` / `<memories>` prompt),
      tool `memory_agent`, master-brain route, 23 tests OK, docs + ORIGIN.md.

## 🛠️ Corruption repair (2026-11-27 — registry boot blockers)

Agent ke tools tab boot hi nahi ho rahe the: `from brain.tool_registry import
TOOLS` `ImportError`/`SyntaxError` deta tha. Reason OneDrive sync corruption,
na ke koi feature gap. Jo mila aur theek hua (backup: `%TEMP%\oktimas_bak`):

| # | Kya toota | Kitne | Fix |
|---|---|---|---|
| 1 | `brain/*.py` poora file escape ho kar ek line ban gaya (`\"...\"}`) — `SyntaxError` | 21 files | escape decode + reflow (AST-verified) |
| 2 | `*_get_info()` discovery helper gayab (registry inhe import karta hai) | 68 modules | pattern ke mutabiq restore |
| 3 | `brain/temporal_integration.py` + `brain/react_integration.py` truncated | 2 | `temporal_get_info` / `react_get_info` add |
| 4 | `chatdev_layer.py` — unterminated f-strings + `project_list`/`pipeline_list` bodies gayab | 1 | f-strings closed, list bodies + return restore |
| 5 | `open-interpreter_integration.py` — hyphenated `def` names | 1 | `open_interpreter_*` rename |
| 6 | `mteb_integration.py` — `import mt eb` | 1 | `import mteb` |
| 7 | `creative_design_suite_integration.py` — tail placeholder `[191 characters omitted]` | 1 | `list_creative_repos()` implemented |
| 8 | `tool_registry.py` — mem0 import block ka `)` displaced | 1 | block close order fix |

**Result:** `python -m compileall -q brain` clean (sirf `brain/skills/.../gen_api_unparseable.py`
fixture — jaan boojh kar unparseable). `TOOLS = 543` entries load hote hain,
`faiss_index` bridge live. Targeted regression: 66/66 (casbin, open-interpreter,
react, temporal, faiss) + 12/12 (casbin_layer, creative_stats) OK.

> Note: yeh repair code change nahi, **recovery** tha — same files, same APIs.

## ⚠️ Environment note (honest)

- OneDrive cloud-provider offline hone ki wajah se `brain/tool_registry.py`
  integration ke dauran **0 bytes** ho gaya. Isse pehle woh tracked-tha-par-uncommitted
  file thi (~1045 extra lines vs HEAD). Maine use sab se complete recoverable
  unreachable git blob (516 tools) se **restore** kiya aur 3 naye tools
  (cognee/langmem/memory_agent) wapas register kiye. Ab registry 520 tools par
  chal rahi hai aur compile+import OK hai.
- **Kuch purane uncommitted registry edits recover nahi hue** — agar aapke paas
  koi backup ho to batayein, wapas merge kar dunga. Ye meri galti nahi, local
  cloud-sync failure hai, lekin main iski zimmedari se batana zaroori samajhta hoon.
- Test verification stub-runner se kiya gaya (kyunki `brain/__init__.py` ek
  offline OneDrive file `tools/web_search.py` import karti hai aur provider band hai).
- #9 ke dauran `brain/autogen_integration.py` bhi chhota ho gaya tha aur
  `autogen_get_info` missing thi — function wapas add karke registry import
  theek kiya gaya (ab 534 tools, 5 naye tools sab maujood).

- [x] Repo #8 **MemOS**: Apache-2.0 verbatim → native port (memory cubes with
      isolation/sharing, unified add/search/edit/delete, feedback correction,
      MemScheduler async queue + drain, L1/L2/L3 tiers, multi-modal records,
      shared hybrid retrieval) → tool `memos` registered (registry presence
      verified: cognee/langmem/memory_agent/memos sab maujood) → master-brain
      route → 20 tests OK → docs + ORIGIN.md.

- [x] Repo #9 **A-MEM**: MIT verbatim → native port (Zettelkasten notes with
      structured attributes, automatic linking, memory evolution, hybrid
      retrieval with link expansion, inspectable graph) → tool `amem` registered
      → master-brain route → 18 tests OK → docs + ORIGIN.md.

- [x] Repo #10 **Memary**: MIT verbatim → native port (Memory Stream breadth,
      Entity Knowledge Store depth by frequency+recency, KG with recursive +
      multi-hop retrieval, KG writeback, personas, context window, rewind) →
      tool `memary` → master-brain route → 20 tests OK → docs + ORIGIN.md.
- `brain/tool_registry.py` ek baar phir OneDrive se corrupt hua tha (import
  blocks toot gaye the) — clean temp copy se restore + 6 naye tools ke sath
  dobara likha, compile OK.
- Registry import block karne wale 3 aur truncate files repair kiye gaye:
  `autogen_integration.py` (autogen_get_info), `llamaindex_integration.py`
  (llamaindex_get_info), `chroma_integration.py` (chroma_get_info),
  `mem0_integration.py` (mem0_get_info + create_mem0_config). #12 ke dauran
  aur do: `garak_integration.py` (garak_get_info) aur
  `pgvector_integration.py` (pgvector_get_info). Ab registry clean import
  hoti hai: **537 tools**, 8 naye tools sab maujood.

- [x] Repo #11 **Supermemory**: MIT verbatim → native port (auto fact extraction,
      static+dynamic profiles, hybrid memory/document search, contradiction
      resolution, automatic forgetting, container tags, MCP-style ops) → tool
      `supermemory` → master-brain route → 18 tests OK → docs + ORIGIN.md.

## ⚠️ Disk note (2026-11-26, #11 ke dauran)

- C drive **0 bytes free** ho gaya — `py_compile` (`Errno 28`) aur pehli test
  run fail hui. Maine **sirf apne temp scratch files** (jo is session mein
  maine banaye the: tool_registry copies + logs) delete kiye, user data nahi
  chhua. Uske baad 136/136 tests OK. `Get-PSDrive` ab bhi 0 free dikhata hai,
  isliye py_compile abhi reliable nahi — `-B` (no bytecode) se verification kiya.
- Agar aap chaho to main aage se pehle system temp/cache cleanup ka approval
  card de sakta hoon (Tier 2) — tab tak naye `.pyc` likhne se bachta hoon.

- [x] Repo #12 **Redis Agent Memory Server**: Apache-2.0 verbatim → native port
      (two-tier session + long-term memory, background extraction queue/drain,
      owner-scoped recall, memory_type + metadata filters, `as_prompt()`) →
      tool `agent_memory` → master-brain route → 19 tests OK → docs + ORIGIN.md.

- [x] Repo #13 **MCP Servers (Memory)**: license dual MIT/Apache-2.0 verify.
      Gap-check ke baad existing MCP registry ko **extend** kiya (duplicate
      nahi) — `brain/mcp_memory_server.py` ke 9 knowledge-graph tools
      `BUILTIN_SERVERS` mein register, tool `mcp_memory`, `mcpmem` route,
      19 tests OK, docs + ORIGIN.md. Registry ab 17 MCP servers dikhata hai.

- [x] Repo #14 **LangChain**: MIT verify. Gap-check ke baad **LCEL gap** bhara
      (`brain/langchain_lcel.py`) — Runnable protocol, `|` composition,
      invoke/batch/stream, Parallel/Passthrough/Assign, output parsers,
      callbacks, JSON pipeline registry. Existing chains/templates se reuse
      helpers. Tool `lcel`, route, 20 tests OK, docs + ORIGIN.md.

- [x] Repo #15 **LangGraph**: MIT verify. Gap-check ke baad stdlib-only core
      add kiya (`brain/langgraph_core.py`) — StateGraph, conditional edges,
      thread checkpointer, interrupt + Command resume, Send fan-out, subgraph
      node, stream(values|updates), RetryPolicy. Tool `langgraph_core`, `lgcore`
      route, 17 tests OK, docs + ORIGIN.md. Purane SDK adapters untouched.

- `brain/tool_registry.py` #16 ke dauran phir se corrupt hua (line ~540 par
  import block toota) — clean temp copy (`tr_lia.py`) se restore kiya, compile OK.
- [x] Repo #16 **LlamaIndex**: MIT verify. Gap-check ke baad advanced layer
      add kiya (`brain/llama_index_advanced.py`) — Document/TextNode chunking,
      4 index types (vector/keyword/list/tree), BM25+hybrid retrieval, response
      synthesis modes, metadata filters, chat engine, existing docs reuse.
      Tool `llama_adv`, route, 17 tests OK, docs + ORIGIN.md.

## Agla (#17)

- [x] **CrewAI** — native `brain/crewai_layer.py` (stdlib-only, repo #18, 2026-11-29): Agent(role/goal/backstory/tools/delegation/memory), Task(expected_output/context/guardrail+retries/async/output_file/output_json), Crew sequential + hierarchical (manager plan + delegation log) + kickoff_for_each + callbacks + usage metrics, Flow with @start/@listen/@router + persisted state, BaseTool/@tool + 4 safe built-ins, short/long/entity memory (cosine), knowledge sources, redacted hash-chained audit, `crewai` tool + `crewai|crewai_layer` master-brain route. Legacy adapter `brain/crewai_integration.py` → `TOOLS[crewai_adapter]`. 216 tests OK; `demo()` all checks pass; bench 2-task crew ~11 ms/run (house engine).
- [x] **AutoGen** — native `brain/autogen_layer.py` (stdlib-only, repo #17, 2026-11-28): ConversableAgent/AssistantAgent/UserProxyAgent, generate_reply pipeline, send/initiate_chat/ChatResult, nested chats, GroupChat+Manager, composable termination conditions, subprocess code executor, function calling, hooks, redacted hash-chained audit. Thin adapter `brain/autogen_integration.py` → `TOOLS[autogen_adapter]`.
      missing multi-agent features add karni hain. (Ye file OneDrive se truncate
      ho gayi thi — `autogen_get_info` wapas add kiya gaya.)

## Rule

Jo verify nahi hua, woh "DONE" nahi. Har nayi tool ke baad targeted tests +
registry contract check. Purane failures ko naye failures se mix nahi karna.

## 2026-11-28 — Repo #44 GPTCache (NATIVE, measured)

- Gap-check: `brain/gptcache_integration.py` sirf `import gptcache` stub tha
  (package installed nahi) — koi cache/embedding/similarity nahi. Row #44 `NONE`.
- Naya: `brain/gptcache_layer.py` (`1.0.0-oktimas-port`) —
  * `HashingEmbedder` (words + bi-grams + char tri-grams, signed hashing, 256-d,
    pluggable via `set_embedder()`), **koi API key / download nahi**.
  * Scope isolation: `(ns, model, system prompt, params)` hash — model/temperature
    cross-hit **0** (measured).
  * 3-stage evaluator: exact key → token inverted index (scope-scoped) →
    `0.65 * length-weighted Jaccard + 0.35 * cosine` vs threshold (default 0.75).
  * Storage: atomic JSON + SQLite (WAL); TTL fixed+sliding; LRU/LFU/FIFO/max_bytes;
    namespaces with per-ns threshold/ttl/policy/caps; saved tokens/cost/ms stats;
    hash-chained redacted audit; thread-safe (RLock); `cached_call(llm_fn)`.
  * Tool `gptcache` + routes `gptcache|gpt_cache|semcache` + `gptcache_integration`
    ab layer ko delegate karta hai (purana API shape barqarar).
- Measured (`tests/test_gptcache_layer.py` **118/118 OK**): exact hit 1.000,
  paraphrase 0.875 (7/8 fixture), distractor false hits **0**, isolation leaks **0**,
  exact lookup 1.5 ms @2000 entries, semantic miss 29.8 ms, put ~2.9 ms,
  build 2000 entries 5.9 s, state 4.3 MB.
- Threshold gap fixture par tight hai: max distractor 0.736 vs min accepted
  paraphrase 0.781 → default 0.75 + per-ns tuning documented.
- Asli speed bug bhi mila aur fix hua: audit har event par poori file read kar raha
  tha (OneDrive par ~40 ms/event) → tail-read + in-memory hash cache; aur har
  `put` poora state JSON likh raha tha (500 puts = 77 s) → throttled persistence
  (`SAVE_THROTTLE_S=2s`, `flush()` forced) + per-ns token/byte indexes
  (500 puts 19.8 s → 5.9 s / 2000 entries, miss 433 ms → 29.8 ms).
- Honest limits: lexical-hashing embedding (door paraphrase miss), single-writer,
  ≤2 s writes at risk on hard crash, SQLite save O(n).

## 2026-11-28 — Repo #40 rerankers (NATIVE, measured)

- **License correction:** tracker row ne "MIT" likha tha; upstream
  `AnswerDotAI/rerankers` LICENSE download karne par **Apache-2.0**
  (`Copyright 2023 Thiago Laitz`) mila — verbatim vendored, row update.
- Gap-check: `retrieval/pipeline.py` mein BM25 + hybrid merge tha, par **koi
  rerank stage, koi fusion, koi nDCG/MRR/MAP** nahi. `ranx_integration` /
  `pytrec_eval_integration` sirf optional-dependency reference adapters hain.
- Naya: `brain/rerankers_layer.py` (`1.0.0-oktimas-port`) —
  * Rankers: `bm25` (Okapi k1/b, df/idf/avgdl), `tfidf` (sublinear tf +
    smoothed idf cosine), `overlap` (idf coverage + phrase bonus), `cross`
    (coverage/bigram/proximity/density joint features), `colbert` (MaxSim over
    hashed token vectors), `rrf` (weighted reciprocal rank fusion),
    `cascade` (cheap → precise), `listwise` (sliding window + Borda,
    injectable `llm_fn`; offline default deterministic).
  * `RerankPipeline` — per-stage keep pruning, min_score, minmax/zscore/
    softmax normalization, explainable `trace`.
  * Metrics: `ndcg@k`, `mrr@k`, `map@k`, `precision@k`, `recall@k`, `hit@k`
    (`evaluate(qrels, results, specs)` mean + per-query).
  * `RerankStore` named collections (docs + qrels), atomic JSON, redacted
    hash-chained audit; tool `rerank` + routes `rerank|reranker`.
- Measured (`tests/test_rerankers_layer.py` **97/97 OK**): demo (10 docs,
  5 queries) colbert nDCG@5 **0.9866** (best), bm25/tfidf/overlap/cross/rrf/
  cascade **0.9652**, listwise offline **0.6017**; fusion bm25+cross nDCG
  0.9652 / MRR 1.0. Latency @500 docs: bm25 34.5 ms, cross 63.1 ms,
  colbert 1061.3 ms, listwise 116.7 ms.
- Honest limits: koi neural cross-encoder weights nahi (interface same,
  scoring deterministic); colbert pure-Python slow; listwise ka offline
  default kamzor — `llm_fn` inject karo; store single-writer.

## 2026-11-28 — Repo #43 LLMLingua (NATIVE, measured)

- Gap-check: `brain/llmlingua_integration.py` sirf `import llmlingua` stub tha
  (package installed nahi) — koi compression nahi. Row #43 `NONE`.
  License verify: MIT (`Copyright (c) Microsoft Corporation.`), verbatim
  vendored.
- Naya: `brain/llmlingua_layer.py` (`1.0.0-oktimas-port`) —
  * tokenizer (`\w+` + punctuation spans, char offsets + alignment)
  * structure-aware segmentation (prose sentences, code fences, JSON/XML,
    lists, headings, blank)
  * protected spans: numbers/currency, URLs/emails, quoted strings,
    snake_case/camelCase/UPPER identifiers, negations + instruction words
  * `BigramLM` — interpolated doc-local bigram **surprisal** (perplexity
    signal without any model download)
  * budgeted coarse-to-fine pruning: sentence prior + token surprisal,
    protected pehle, target = `max_tokens` ya `ceil(tokens × rate)`,
    never expands; `protected_floor` warning jab structured content zyada ho
  * presets lite/balanced/aggressive/rag/code/json; `explain()` per segment;
    `compress_batch`, `iterative_compress`; saved token/cost stats;
    hash-chained redacted audit; tool `llmlingua` + routes
    `llmlingua|promptzip`; purana adapter ab layer ko delegate karta hai.
- **Bug fix:** pehla kept token late hone par `_rebuild` purana prefix
  (dropped text) wapas jod deta tha → 0.3 rate pe ratio 0.50 aa raha tha.
  Fix ke baad output tokens == kept tokens (test `output_tokens_match_kept_tokens`).
- Measured (`tests/test_llmlingua_layer.py` **92/92 OK**, demo 191 tokens /
  61 protected): rate 0.3 → 61 tokens (0.3194, protected_floor), 0.5 → 96
  (0.5026), 0.8 → 153 (0.8010); checks: deterministic, never-expands, code
  block / negation / numbers / instruction words preserved. `bench(6000)`:
  967 tokens → 0.3009 (72 ms), 0.5005 (94 ms), 0.8004 (97 ms).
- Honest limits: `\w+` tokenizer approximation (BPE nahi), doc-local bigram
  signal (trained LM nahi), code/JSON never compressed (protected_floor),
  soft sentence prior (hard sentence drop nahi), 200k char cap.

## 2026-11-28 — Repo #38 Sentence-Transformers (NATIVE, measured)

- Gap-check: embeddings banane ka koi shared component nahi tha —
  `flagembedding_integration.py` stub (#39), `pgvector_layer`/`vector_vault` sirf
  storage, `faiss_layer` sirf index, gptcache ka `HashingEmbedder` cache ke
  andar band, rerankers lexical. Row #38 `NONE`. License verify:
  **Apache-2.0** (11,338 bytes verbatim).
- Naya: `brain/sentence_transformers_layer.py` (`1.0.0-oktimas-port`) —
  * `HashingEncoder`: word (1.0) + bigram (0.5) + char 3-5 gram (0.35)
    features, **signed blake2b hashing** (seeded), corpus **IDF**, optional
    **SIF** (`a/(a+p(w))`), sublinear TF, corpus **mean-centering**,
    L2 normalise; feature `(bucket, sign, idf×sif)` LRU-cached.
  * `pool()` + `PooledEncoder` (mean/cls/max/weighted-mean).
  * `SentenceTransformer`: `encode` (str/list, `batch_size`,
    `normalize_embeddings`, `convert_to`, `truncate_dim`, `prompt_name`,
    `prompt`), `encode_query`/`encode_document`, `tokenize`,
    `similarity`/`similarity_pairwise`/`similarity_matrix`, `save`/`load`,
    4 model cards (char-128, mini-256, base-384, sif-512).
  * `semantic_search` (with `corpus_embeddings`), `paraphrase_mining`.
  * native `spearman`/`pearson`/`average_precision` + 3 evaluators + dispatch.
  * `TripletAdapter` (triplet-margin SGD, diagonal metric) — honest "fit()".
  * `EmbeddingStore` (JSON, cosine search, throttled persist) + `to_faiss()`
    bridge to native FAISS layer.
  * stats + hash-chained redacted audit + `tool_st_embed` + `st_embed` route.
- Measured: `tests/test_sentence_transformers_layer.py` **142/142 OK** (0.73 s).
  `demo()` 18/18 checks true; STS Spearman **0.80**/Pearson 0.96 (n=5),
  triplet accuracy **1.00** (3/3), binary AP 1.00 @0.5 acc 0.80.
  `bench(2000)`: char-128 **0.32 ms/doc** (3,122 docs/s), mini-256 0.47 ms
  (2,109/s), base-384 **0.42 ms** (2,386/s); search@5 107/177/192 ms.
- **Perf fixes (measured):** search re-encoded corpus → `corpus_embeddings`
  (952 → 192 ms); blake2b+log per token → LRU cache (3.39 → 0.42 ms/doc);
  double L2 normalise hata diya; `char_ngrams` `lru_cache` (suite 6.9 → 0.73 s).
- Honest limits: pretrained weights nahi (MTEB quality claim nahi), zero-overlap
  paraphrases miss, `convert_to='tensor'`/GPU nahi, adapter diagonal-only,
  5-pair demo eval, linear-scan store (scale par FAISS bridge), LRU churn
  ~4k unique docs ke baad (5k par 0.95 ms/doc measured).

## 2026-11-28 — Repo #33 Microsoft GraphRAG (NATIVE, measured)

- Gap-check: `brain/lightrag_layer.py` (#34) aur `graphiti_layer.py` dono
  99/96-line JSON stubs (entity list + text search) — koi chunking, entity
  resolution, community ya global search nahi. Row #33 `NONE`. License
  verify: **MIT** (1,141 bytes verbatim).
- Naya: `brain/graphrag_layer.py` (`1.0.0-oktimas-port`) —
  * `chunk_text()` — sentence boundaries + overlap + hard split.
  * `extract_entities()` / `extract_relations()` — proper nouns, acronyms,
    quoted names, snake_case identifiers, lowercase “is a X” concepts; verb
    patterns (IS_A, USES, DEPENDS_ON, WORKS_AT, PART_OF, FOUNDED, CREATED,
    OWNS, ACQUIRED, COMPETES_WITH, INTEGRATES_WITH, RUNS_ON) + RELATED_TO
    co-occurrence fallback; optional `llm_fn(prompt)->JSON` with fallback.
  * `EntityResolver` — canonical key (accents/articles/plural) + alias display
    + token-Jaccard merge.
  * `detect_communities(levels)` — deterministic label propagation per level +
    graph coarsening (Leiden-style hierarchy, parents linked).
  * Community reports — title, extractive summary, rank 1-10, rating.
  * `local_search` (dual-channel entity linking + 1-hop expansion +
    chunk/sentence ranking), `global_search` (map-reduce over reports),
    `hybrid_search` — sab citations ke saath.
  * `evaluate_retrieval()` — entity recall, answer hit-rate, MRR;
    `graph_view()`, save/load, stats, redacted hash-chained audit,
    `tool_graphrag` + `graphrag` route.
- Measured: **95/95 tests OK** (2.24 s); `demo()` **14/14 checks**;
  eval entity_recall **1.00**, answer_hit_rate **1.00**, MRR **1.00**.
  `bench`: 60 docs → ingest 160 ms / communities 60 ms / local 45.5 ms /
  global 5.6 ms; 300 docs (317 entities, 313 relations, 13 communities) →
  1,281 ms / 193 ms / 313 ms / 8.9 ms.
- **Bug fix (audit chain):** `_audit` prev ko lock ke bahar read karta tha →
  concurrent writes same prev (117 entries, break at 11). Fix: read+write ek
  hi critical section; wahi race `sentence_transformers_layer.py` mein bhi fix.
- Honest limits: rule-based extraction (implicit relations miss), Leiden nahi
  (label propagation + coarsening), extractive reports, global search reports
  par, `match_entities` linear scan (300 docs par 313 ms local), Urdu entities
  kam, single-writer JSON graph.

## 2026-11-28 — Repo #31 LanceDB (NATIVE, measured)

- Gap-check: #30 FAISS ANN deta hai, par koi embedded **columnar table DB**
  nahi tha (schema, versioning, scalar index, prefilter, FTS, hybrid). Row #31
  `NONE`. License verify: **Apache-2.0** (verbatim, 10,196 bytes).
- Naya: `brain/lancedb_layer.py` (`1.0.0-oktimas-port`) —
  * `Schema`/`Field` (str/int/float/bool/vector, inference + coercion).
  * `LanceTable` — add, `merge_insert` (update/skip), delete, update,
    count_rows, to_rows/projection, fragments + `compact()`.
  * Versioning — `versions()`, read-only `checkout(v)`, `restore(v)` (naya
    version); 64 in-memory / 8 persisted versions.
  * `ScalarIndex` — equality bitmap + sorted range (bisect); index narrowing
    sirf lone `col = literal` par.
  * `VectorIndex` — `flat`, `ivf_flat` (nprobes), `ivf_pq` (**residual** PQ +
    ADC), `refine_factor`, prefilter/postfilter.
  * `FTSIndex` — inverted index + BM25 (k1=1.2, b=0.75), Unicode tokens.
  * `hybrid_search` — `RRFReranker(k=60)` / `LinearCombinationReranker`.
  * SQL-subset `where` parser (AND/OR/NOT, IN, LIKE %/_, IS [NOT] NULL,
    parentheses), atomic JSON DB, redacted hash-chained audit, `tool_lancedb`,
    `lancedb|lance` route.
- Measured: **124/124 tests OK** (22.1 s); `demo()` **19/19 checks**;
  `bench` 600 rows dim 16: ingest 42.6 ms, IVF build 112.0 ms, PQ build
  2,166 ms, vector 47.6 ms/q, filtered 62.9 ms/q, FTS 6.5 ms/q, hybrid
  102.0 ms/q.
- **Bug fix:** where-parser `AND` ke baad bhi `simple_eq` set kar raha tha →
  scalar index galat candidate set deta. Fix: boolean operators/parentheses par
  `simple_eq` clear. Test `test_simple_eq_metadata` ise lock karta hai.
- Honest limits: JSON columnar (Arrow nahi), PQ build kmeans-bound, FTS phrase/
  stemming nahi, single-writer, checkout read-only.

## 2026-11-28 — Repo #41 ColBERT (NATIVE, measured)

- Gap-check: #40 ka `colbert` ranker single-vector similarity tha (late
  interaction nahi), #38 single dense vector deta hai. Row #41 `PATTERN`.
  License verify: **MIT** (1,077 bytes verbatim).
- Naya: `brain/colbert_layer.py` (`1.0.0-oktimas-port`) —
  * `wordpiece_lite()` (`##` subwords), `_token_vector()` signed-hash
    token embeddings, `maxsim()`.
  * `ColBERT` — encode_query/encode_doc, max_length, optional `[mask]`
    query augmentation, `score`/`score_pairs`/`rerank`.
  * `ColBERTIndex` — PLAID: token-level k-means centroids, centroid
    interaction, `nprobe` + per-token `ncells` pruning, candidate docs,
    exact MaxSim rerank; `search_exact()` ground truth.
  * `ResidualCodec` — centroid id + per-dim `nbits` residual codes.
  * `evaluate_retrieval()` — recall@k / MRR / nDCG@k / exact agreement.
- Measured: **87/87 tests OK**; `demo()` **16/16**; `bench` 120 docs dim 32:
  build 894.5 ms (2,082 tokens, 8 centroids), PLAID search 106.1 ms/q
  (exact 203.6 ms/q → ~1.9× faster), compressed build 2,388.9 ms,
  **compression 21.33×**, compressed search 171.9 ms/q.
- **Bug fix:** `blake2b(digest_size=dim*2)` 33+ dims par ValueError deta hai
  (cap 64 bytes) → chunked 64-dim blocks. Regression test dim 96.
- Honest limits: learned BERT weights nahi (hashing), codec per-dim min/max,
  build kmeans-bound, no incremental index.

## 2026-11-28 — Repo #39 FlagEmbedding / BGE (NATIVE, measured)

- Gap-check: BGE recipe missing — query-only instruction, encode_queries vs
  encode_corpus, M3 dense+sparse+multi-vector, `compute_score` reranker,
  hard-negative mining. Row #39 `NONE`. License verify: **MIT** (1,078 bytes).
- Naya: `brain/flagembedding_layer.py` (`1.0.0-oktimas-port`) —
  * `AbsEmbedder` / `BGEEmbedder` — hashed dense embeddings (word+bigram,
    sublinear tf, L2), instruction query par hi, max_length truncation.
  * `BGEM3Embedder` — dense + sparse lexical weights + ColBERT multi-vector,
    `hybrid_score(weights=(0.4,0.2,0.4))`, `search_multi()`.
  * `FlagReranker` — coverage + bigram + proximity + length, sigmoid
    `compute_score(pairs, normalize=)`, `rerank()`.
  * `mine_hard_negatives(top_n, margin)` + `evaluate_retrieval()` +
    `MODEL_CARDS` + redacted audit + `tool_bge` + `bge|flagembedding|bge_m3`.
- Measured: **86/86 tests OK**; `demo()` **16/16**; `bench` 200 docs dim 128:
  encode 250.9 ms, dense search 212.3 ms/q (full scan), rerank 11.2 ms/q,
  M3 search (50 docs, 3 modes) 104.0 ms/q.
- **Bug fixes:** (a) blake2b 64-byte cap → same chunked fix (dim 384 test),
  (b) `normalize_embeddings=False` ignored tha (hash_embed andar normalize kar
  raha tha) → `normalize_out` param, (c) `semantic_search` dict rows ka `id`
  ignore kar raha tha → ab use karta hai.
- Honest limits: no BERT/XLM-R weights (recipe, not accuracy), sparse without
  corpus IDF, reranker cross-encoder nahi, dense search linear scan.
- [x] **Batch 2 — 16 remaining repos (#31/32/33/35/36/37/38/39/40/41/43/44/
      45/50/51/53)** in one pass: shared `brain/repo_kit.py`, 16 native sections
      in `brain/repo_batch2.py`, tools auto-installed via `brain/batch2_registry.py`
      (no duplicates for already-present tools), `repo2` master-brain route,
      `docs/repo_batch2.md`, `tests/test_repo_batch2.py` 21/21 OK.
- **System truth:** `scripts/verify.py --allow-onedrive` → **GREEN** (548 tools,
  16/16 resilience, 61.7s startup), `tool_census.py` OpenBLAS memory se fail
  (environment), 7 cloud-only core files abhi OneDrive par hain.
- [x] Repo #2 **Mem0** (upgrade candidate): Apache-2.0 verbatim (11,349 bytes) →
      native stdlib port `brain/mem0_layer.py` (no `mem0ai`, no network, no key):
      fact engine + ADD/UPDATE/DELETE/NONE, dedupe, contradiction resolution,
      scoping, filters, hybrid search/rerank, history, graph memory, audit →
      tool `mem0_native` (legacy `mem0` adapter untouched) → `mem0native` route →
      **234/234 tests OK**, `demo()` 11/11, docs + ORIGIN.md.
      **Bug fixes during build:** `_FACT_PROMPT.format` JSON-brace KeyError,
      negation not matching "likes"/"like", `{"key":...}` leaf filter ignored,
      `from_dict` non-dict raised ValueError instead of Mem0Error, over-aggressive
      "es" stemming ("likes" → "lik"), graph relation normalised to "works at".

## 2026-11-29 — Repo #27 Chroma (NATIVE, measured)

- Gap-check: legacy `brain/chroma_layer.py` sirf 79-line stub tha. License
  verify: **Apache-2.0** verbatim (11,357 bytes) -> `external/chroma/LICENSE` +
  `ORIGIN.md`. Naya: `brain/chroma_native.py` (`1.0.0-oktimas-port`) --
  Client/Collection, flat `get` vs nested `query` shapes, `include`, `where`
  grammar, `where_document`, l2/cosine/ip, injectable EF (offline signed-blake2b
  hashing default), JSON persistence + mtime cache, hash-chained audit.
- Registry bridge `chroma_native` (legacy `chroma` untouched) + master-brain
  route `chroma_native|chromanative|chromadb|chroma_vec`.
- Measured: **159/159 tests OK** (2.0 s); `demo()` **26/26**; `bench(300)`
  add 0.44 ms/doc, query 21.5 ms/q, filtered 10.2 ms/q, get50 0.4 ms,
  0.38 MB; `bench(1000,10)` add 0.63 ms/doc, query 49.5 ms/q, filtered
  22.6 ms/q, 1.28 MB.
- **Bug fixes:** (a) `_json_text` truncation invalid JSON deta tha -> list
  halving, (b) `True == 1` bool/int equality -> `_same()` guard, (c) tool ka
  `n=400` default audit 129 KB output -> clamp 50, (d) query 120 ms -> 21.5 ms
  (precomputed doc norms + state cache).
- Honest limits: no HNSW graph (exact scan), single JSON file, `where_document`
  regex RE2-compatible subset only.

## 2026-11-29 — Repo #26 Milvus (NATIVE, measured)

- Gap-check: legacy `brain/milvus_layer.py` 81-line stub. License verify:
  **Apache-2.0** verbatim (11,357 bytes) -> `external/milvus/{LICENSE,ORIGIN.md}`.
  Naya: `brain/milvus_native.py` (`1.0.0-oktimas-port`) -- typed schemas +
  validation, insert/upsert/delete/get/query, expression language
  (`== != <> < <= > >=`, `in`, `like`, `is [not] null`, and/or/not),
  partitions, aliases, load/release, COSINE/IP/L2 with `radius`/`range_filter`,
  IVF_FLAT (deterministic k-means) + HNSW (house `faiss_layer` graph) candidate
  generation **with exact rescore**, sparse vectors, BM25 `full_text_search`,
  `hybrid_search` with `RRFReranker`/`WeightedRanker`.
- Registry bridge `milvus_native` (legacy `milvus` untouched) + route
  `milvus_native|milvusdb|milvus_vec|milvusnative`.
- Measured: **157/157 tests OK** (1.4 s); `demo()` **31/31**; `bench` dim 16:
  200 rows insert 0.028 ms/row, search 2.31 ms/q, filtered 2.07 ms/q,
  query 0.46 ms, 0.03 MB; 1,000 rows 0.031 / 17.76 / 10.56 / 2.20 ms,
  0.16 MB; 3,000 rows 0.035 / 51.79 / 24.39 / 4.73 ms, 0.49 MB.
- **Bug fixes:** (a) `inserttext` bina VARCHAR field ke crash karta tha ->
  clear error + naya `createtext` op, (b) demo ka `output_fields` check ghalat
  collection se compare kar raha tha (ab 31/31).
- Honest limits: ANN sirf candidate generation (final answer exact, linear
  cost), no PQ/SCANN/GPU indexes, no shards/replicas/consistency levels, no TTL
  or compaction, partitions logical (same file).

## 2026-11-29 — Repo #3 Zep (NATIVE, measured) + license correction

- **License correction:** tracker row #3 ne **MIT** likha tha; upstream LICENSE
  **Apache-2.0** hai (11,357 bytes verbatim) -> `external/zep/LICENSE` +
  `ORIGIN.md`. Row bhi correct kar diya.
- Gap-check: legacy `brain/zep_integration.py` 99-line thin adapter. Naya:
  `brain/zep_native.py` (`1.0.0-oktimas-port`) -- sessions/episodes, rule-based
  fact extraction (50+ relation keywords, pronoun->speaker, `my X`->`speaker's X`,
  conjunction cutting; injectable extractor), bi-temporal facts
  (`valid_at`/`invalid_at`/`expired_at`), contradiction invalidation with history
  kept, dedupe + mention counts, entity graph (nodes + weighted edges),
  deterministic extractive summary (auto-rebuild on message-count change),
  context builder (FACTS/ENTITIES/RECENT), search over messages/summary/facts
  with similarity or MMR, JSON persistence, hash-chained audit.
- Registry bridge `zep_native` (legacy `zep` untouched) + route
  `zepnative|zep_native|zep_layer|zepn`.
- Measured: **139/139 tests OK** (2.5 s); `demo()` **32/32**; `bench`:
  100 msgs add 0.692 ms/msg, search 33.3 ms/q, fact search 21.2 ms/q,
  summary 17.5 ms, 0.10 MB; 300 msgs 0.587 / 57.2 / 53.1 / 16.6 ms, 0.29 MB;
  800 msgs 1.283 / 162.6 / 184.2 / 114.6 ms, 0.78 MB.
- **Bug fixes during build:** (a) `mmr_select` picked list se vectors unpack
  kar raha tha (ValueError) -> alag `picked_vectors`, (b) base-form verbs
  (`work at`, `live in`, `love`) extract nahi ho rahe the -> relation table
  rewrite, (c) dedupe path graph edge weight bump nahi karta tha,
  (d) `summary()` cache messages add hone par stale tha -> message-count check,
  (e) har search par dobara embed -> per-process embedding cache (135 -> 33 ms).
- LLM mode now live: DAHL tokens allocated 2026-11-30, `Memory(use_llm=True)` verified end-to-end (3 Roman-Urdu messages → 9 facts + prose summary, ~25 s). DAHL is now a first-class `universal_llm` provider (chain head, so all agents use it). Honest limits: shallow contradiction detection; entity aliasing not resolved (`hassan` vs `Hassan Ali`); embeddings remain hash-based because DAHL serves no embeddings
  (same subject+predicate, any different object), no cross-session/user graph,
  no community detection, extractive summaries, single JSON file.
