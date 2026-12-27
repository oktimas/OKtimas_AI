# Langfuse Observatory Layer v1.0 — (repo #10-nayi-list / #59-purani)

`brain/langfuse_layer.py` — LLM observability ka native toolkit:
[langfuse/langfuse](https://github.com/langfuse/langfuse) (**split
license** — core/SDK MIT-Expat, `ee/` proprietary; root LICENSE verbatim
`external/langfuse/LICENSE`, provenance `external/langfuse/ORIGIN.md`).

Platform (TS server + ClickHouse) nahi — wo concept laya gaya jo LLM
agent ke trace/eval kaam aata hai, sab **local SQLite** (WAL).

## Kya milta hai

| Block | Kya |
|---|---|
| **Traces** | top-level agent-run: name/user/session/tags/status/latency; start + end + list + filter |
| **Spans** | nested timeline: parent_id, input/output (redacted), status, duration_ms |
| **Generations** | LLM call: model/prompt/completion/usage-in/out/**cost** (price map) |
| **Cost engine** | `brain/data/langfuse_prices.json` — model globs (`gpt*`) + `default`, per-1K rates; cost aggregates reports |
| **Events** | point-in-time entries per trace |
| **Scores** | trace-anchored numeric feedback + `score_mean` global |
| **Prompts** | versioned templates + labels (production/staging), usage counter, `{{vars}}` render (missing vars reject) |
| **Datasets** | eval items (input/expected) + runs (accuracy/passed/total) |
| **Analytics** | cost by model + error rate + latency p50/p95/p99 |
| **Prune** | keep-caps: 3000 traces / 10000 observations / 300 prompt versions (tie-break rowid) |

## Privacy / safety

- Sab local — `brain/data/langfuse.db` (WAL), env
  `OKTIMAS_LANGFUSE_DB` / `OKTIMAS_LANGFUSE_AUDIT_LOG` se override.
- **Koi network call nahi.**
- Secrets redact: sk-/gsk_/AIza/Bearer/ya29. /api_key → `[REDACTED]`
  (input/output/meta/payload/comments sab par); 2000-char truncation.
- Redacted audit row (super_guard `AuditLog` reuse) har write op par.
- `close_all()` — Windows file-lock safe cleanup.

## Commands (`langfuse ...` / `obs ...` — master_brain route + tool `langfuse`)

| Command | Kya |
|---|---|
| `langfuse` / `check` | status view (counts, cost, latency, audit path) |
| `langfuse stats` | JSON stats |
| `langfuse cost` | cost report (by model + error rate) |
| `langfuse trace <name> [session]` | trace banao → id |
| `langfuse span <tid> <name> <dur_ms> <in> <out>` | span log |
| `langfuse gen <tid> <name> <model> <prompt>` | generation log (cost) |
| `langfuse event <tid> <name> [payload]` | event |
| `langfuse score <tid> <name> <value>` | score |
| `langfuse show <tid>` | full trace tree (spans/events/scores) |
| `langfuse traces [n]` / `latest` | recent traces |
| `langfuse prompt add <name> <template>` | prompt vN banao |
| `langfuse prompt list` / `get <name> [v]` | prompts dekho |
| `langfuse prompt label <name> <v> <label>` | production laga do |
| `langfuse prompt render <name> [k=v ...]` | render (usage counted) |
| `langfuse dataset add <ds> <input> [expected]` | item |
| `langfuse dataset list` / `items <ds>` | datasets dekho |
| `langfuse dataset run <ds> <json_results>` | run + accuracy |
| `langfuse errors` / `clean` | error rate / prune (confirm=yes) |

Tool `langfuse` (registry, 16 params, 24 ops) — `never raises`, sab ops
"❌ code: message" style return karte hain. Route `^(langfuse|obs)\b` in
`master_brain.py` (fairseq route ke baad).

## Agent integration (OKTIMAS AN)

```python
from brain.langfuse_layer import Observe
obs = Observe()
tid = obs.trace("crm task", session="s1", tags=["crm"])
obs.span("db lookup", tid, 42.0, "query", "rows=7")
row = obs.generation("answer", tid, "gpt-4o", prompt, completion,
                     usage_in=1200, usage_out=300)
obs.store.add_score("quality", 0.94, trace_id=tid)
obs.store.end_trace(tid, "done", 830.0)
print(obs.show_trace_view(tid))
```

## Tests + proof

- `tests/test_langfuse_layer.py` — **91/91 OK** (2026-11-04, py3.10).
- Registry contract, wiring probe, live demo regression — Wave 23.
