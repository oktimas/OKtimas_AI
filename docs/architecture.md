# OKtimas Architecture v2026-11-23

## Overview
OKtimas is a personal AI agent system designed for maximum power, scale, and outcome-based results.

## Core Components
- **Memory Layer**: SQLite-based memory consolidation with decay and merge functions
- **Knowledge Graph**: Entity/relation extractor + query API for code/concepts/tools
- **RAG v2**: Hybrid BM25+vector search with reranker and citation tracking
- **Tool Schema Validation**: JSON-schema generation, auto-repair, typed error messages
- **Planner v3**: Multi-step planning with budget, retry, and partial-failure recovery
- **Reflection Loop**: Self-critique with max 2 rounds, cost-gated
- **Guardrails v2**: PII/PHI redaction, dangerous content gating, scope-based access control
- **Observability**: Distributed tracing, metrics collection, structured logging, dashboards
- **Prompt Library**: Curated prompts, template system, versioning
- **Skill System v2**: Skill discovery, composition, adaptive learning

## Integration Points
- All subsystems integrate via brain/memory_layer.py
- Knowledge graph extracts from memory layer data
- RAG cites sources from memory layer and knowledge graph
- Guardrails validate tool outputs before generation
- Observability traces all tool calls and plan executions
- Prompt library provides templates for generation
- Skill system adapts based on usage patterns

## Status
- 13/13 Mission 100 Phase B tasks complete
- 7/7 professional modules implemented and tested
- 8,512/8,512 tests passing (golden)
- Worker LIVE

## Phase 1 Status (auto-synced 2026-12-04T16:12:49.307195+00:00)

- Registry freeze v1: **288 repos** sealed (snapshot: `data/freeze_v1/`)
- Compliance pack v1: AGPL no-code-copy 21 | GPL no-code-copy 8 | license-unknown verify: 51 (`docs/COMPLIANCE.md`)
- Phase 1 chain: audit PASS -> consolidation done -> freeze v1 -> compliance v1 -> docs sync (this block)
- Known gaps (honest): 0 dupes; category/mode tagging partial (0 uncategorized, 0 mode-unknown)
