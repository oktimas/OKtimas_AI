# LlamaIndex Advanced Layer — repo #16 (MIT)

**Source:** https://github.com/run-llama/llama_index
**License:** MIT (© Jerry Liu) — `external/llama_index/LICENSE` + ORIGIN.md
**Module:** `brain/llama_index_advanced.py` · **Tool:** `llama_adv` ·
**Tests:** 17/17 OK

## Gap-check pehle
`brain/llama_index_layer.py` mein docs + inverted keyword index + basic query
the. **Missing** tha: nodes/chunking, multiple index types, BM25/hybrid
retrievers, response synthesis, metadata filters, chat engine. Ye module sirf
wo gap bharti hai — purana layer untouched.

## Kya aaya

| LlamaIndex | Native |
|---|---|
| Document + metadata | `add_document()` |
| TextNode + splitters | `sentence_splitter()` / `token_splitter()` / `build_nodes()` |
| 4 index types | `build_index(name, vector|keyword|list|tree)` |
| Retrievers | `retrieve(mode=vector|bm25|keyword|hybrid|tree)` |
| Response synthesis | `synthesize(mode=simple|refine|compact|tree_summarize)` |
| Metadata filters | `build_index(..., filters={...})` |
| ChatEngine | `chat(q, index, session)` (history buffer) |
| Existing docs reuse | `import_existing_docs()` |

## Commands

```
llamaadv check | stats | import_existing | doc_add <text> [source]
llamaadv chunk <text> | build_nodes | build <name> <type>
llamaadv indexes | retrieve <index> <query> [k] [mode]
llamaadv query <index> <question> [mode] | chat <question> [index] [session]
llamaadv audit [n]
```

## Python API

```python
from brain import llama_index_advanced as A

A.add_document("Marie Curie was born in Warsaw. She worked in Paris.", "bio")
A.build_nodes("sentence", 200, 20)
A.build_index("bioidx", "vector")
print(A.retrieve("bioidx", "radium", 3, "hybrid"))
print(A.query_engine("bioidx", "Where was Curie born?", 3, "compact")["answer"])
print(A.chat("tell me more", "bioidx", "s1")["answer"])
```

## Tool

```python
from brain.tool_registry import TOOLS
TOOLS["llama_adv"]["func"]("query", index="bioidx", text="radium")
TOOLS["llama_adv"]["func"]("chat", text="hello", index="bioidx")
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_LLAMA_ADV_STATE` | `brain/data/llama_index_advanced_state.json` |
| `OKTIMAS_LLAMA_ADV_AUDIT` | `brain/data/llama_index_advanced_audit.jsonl` |

## Safety
- Local-only, LLM/network nahi. Chunk caps: 100..4000 chars (sentence),
  20..2000 words (token), 20k nodes max.
- Redacted audit via `super_guard.AuditLog`.

## Limitations
- Synthesis extractive hai (LLM-based generation nahi).
- Tree index extractive 2-level summaries (embedding hierarchy nahi).
- Hybrid retrieval = weighted scores (true RRF rank fusion nahi).
- Chat summary nahi — sirf history buffer.

## Verification
```
stub-runner se tests.test_llama_index_advanced -> 17/17 OK
tool `llama_adv` + `llamaadv` route registered
```
