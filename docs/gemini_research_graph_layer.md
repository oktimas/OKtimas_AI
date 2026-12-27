# Gemini Research Graph Layer v1.0 — repo #51 (Apache-2.0 inspiration)

**Source:** https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart (Apache-2.0)
No upstream code copied. Native OKTIMAS pattern layer.
**Module:** `brain/gemini_research_graph_layer.py` · **Tool:** `gresearch` · **Tests:** 3/3 OK

## Capability
Research-agent graph pattern: generate queries -> web research -> reflect knowledge gaps -> iterate -> finalize answer with citations. Offline deterministic stub; optional `set_llm` / `set_search` hooks for real Gemini/search.

## Commands
`gresearch check | run <query> [loops] | history [n] | audit [n]`
