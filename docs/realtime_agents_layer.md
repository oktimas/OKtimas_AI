# Realtime Agents Layer v1.0 — repo #52 (MIT inspiration)

**Source:** https://github.com/openai/openai-realtime-agents (MIT, OpenAI) — pattern adoption, no upstream code copied.
**Module:** `brain/realtime_agents_layer.py` · **Tool:** `rtagents` · **Tests:** 4/4 OK

## Capability
Native agentic patterns: sequential handoff graph, chat-supervisor escalation, output guardrail hook. Offline deterministic; optional supervisor/guardrail hooks.

## Commands
`rtagents check | graph <name> | run <name> :: <message> | history [n] | audit [n]`
