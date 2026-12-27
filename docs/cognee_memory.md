# Cognee Memory Layer v1.0 — repo #5 (Apache-2.0)

**Source:** https://github.com/topoteretes/cognee · **License:** Apache-2.0
(verbatim `external/cognee/LICENSE`, changes recorded in `external/cognee/ORIGIN.md`)
**Native module:** `brain/cognee_memory.py` · **Tool:** `cognee` ·
**Tests:** `tests/test_cognee_memory.py` (18 tests OK)

## Kya kiya gaya

Cognee ka **memory platform semantics** OKtimas mein native port kiya gaya —
binary copy nahi, balki stdlib-only house implementation jo offline chalti hai
(koi API key, model download ya network nahi).

| Cognee operation | OKtimas function | Kya karta hai |
|---|---|---|
| `remember()` | `remember(text, dataset, session)` | text → chunks → entities/relations → durable graph |
| `recall()` | `recall(query, datasets, strategy, limit)` | hybrid: BM25 + TF-IDF cosine + one-hop graph score |
| `improve()` | `improve(feedback/item_id/session)` | item scoring + session lesson distill |
| `forget()` | `forget(item_id/dataset, confirm)` | dry-run, phir explicit `confirm=yes` |
| Code graph | `ingest_code(source, path)` | Python defs/classes/imports → graph |
| Inspect | `graph_stats`, `graph_export`, `audit_tail` | nodes/edges/audit evidence |

## Recall strategies

- `hybrid` (default): `0.35·BM25 + 0.35·cosine + 0.30·graph`
- `bm25`: pure keyword (sparse)
- `vector`: pure TF-IDF cosine (dense-ish, stdlib `math`)
- `graph`: entity/relation overlap only

## Commands (master brain)

```
cognee check                          # status + usage
cognee stats                          # JSON counters
cognee datasets                       # dataset -> item counts
cognee remember <text> [dataset]      # store into graph
cognee code <python-source-or-path>   # code symbol graph
cognee recall <query> [limit]         # hybrid recall
cognee context <query>                # agent-injectable context string
cognee graph [limit] / cognee export  # inspect nodes/edges
cognee feedback <item-id> <score>     # score a stored item
cognee session start|end <id>         # session lifecycle
cognee distill <session-id>           # promote lessons -> permanent memory
cognee forget item|dataset <value>    # DRY-RUN (default)
cognee audit [n]                      # redacted audit tail
```

## Tool bridge (registry)

```python
from brain.tool_registry import TOOLS
TOOLS["cognee"]["func"](
    op="remember", text="Hassan prefers Roman Urdu", dataset="user")
TOOLS["cognee"]["func"](op="recall", query="Roman Urdu", limit=3)
```

Params: `op, text, dataset, query, limit, strategy, item_id, score, session,
confirm, path, source`. Bridge **kabhi raise nahi karta** — hamesha string.

## Python API (seedhe)

```python
from brain import cognee_memory as cm

cm.remember("Marie Curie was born in Warsaw.", dataset="science")
rows = cm.recall("Where was Marie Curie born?")     # hybrid
print(rows[0]["text"], rows[0]["score"])
print(cm.context("Marie Curie"))                    # inject into agent prompt

cm.session_start("s1")
cm.remember("Deadline Friday 5pm.", dataset="work", session="s1")
cm.improve(feedback="Always cite sources.", session="s1")
cm.improve(session="s1")                            # distill -> lessons dataset

cm.forget(dataset="work", confirm="yes")            # destructive, confirm required
```

## Config (env)

| Env | Default | Purpose |
|---|---|---|
| `OKTIMAS_COGNEE_STATE` | `brain/data/cognee_state.json` | graph state (atomic write via `.tmp` + `os.replace`) |
| `OKTIMAS_COGNEE_AUDIT` | `brain/data/cognee_audit.jsonl` | redacted audit (`super_guard.AuditLog` reuse) |

## Safety

- **Local-only:** koi network/HTTP call nahi, koi secret nahi.
- **Size caps:** `MAX_TEXT=200k`, `MAX_ITEMS=5000`, relations capped at 20k.
- **Path safety:** dataset/session names slug kiye jate hain (`..` reject).
- **Destructive gate:** `forget` pehle dry-run, `confirm=yes` ke bina delete nahi.
- **Audit:** `super_guard.AuditLog` se redacted, append-only.
- **No duplication:** vector DB ya embedding stack naya nahi — BM25/TF-IDF
  stdlib mein, audit existing guard se.

## Limitations (honest)

- Upstream ka server stack (FastAPI, Postgres/Neo4j, GLiNER/torch, dlt, UI,
  MCP service) **port nahi kiya** — heavy + network-dependent hai.
- Entity extraction deterministic regex hai (LLM/GLiNER nahi) — complex
  coreference aur multilingual extraction limited.
- TF-IDF cosine lexical hai; true semantic embeddings nahi (FAISS/sentence-
  transformers alag repos hain, queue mein #30/#38).
- Graph one-hop expansion hai; multi-hop reasoning abhi nahi.

## Verification

```
python -B -m unittest tests.test_cognee_memory -v     # 18/18 OK
python -B -m unittest tests.test_tool_registry_contract  # 3 pre-existing failures, cognee clean
```

Full baseline at the time of integration: 3155 tests, 23 failures + 32 errors
(pre-existing; is session ne naya failure add nahi kiya).
