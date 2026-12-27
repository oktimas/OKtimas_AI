# HippoRAG Layer — native graph RAG (`brain/hipporag_layer.py`)

**Source:** https://github.com/OSU-NLP-Group/HippoRAG · **License:** MIT
(© 2025 OSU Natural Language Processing — `external/hipporag/LICENSE`, ORIGIN.md)

## Kya hai

HippoRAG 2 ("From RAG to Memory") multi-hop retrieval karta hai: documents se
OpenIE-style triples nikaale jaate hain, un se ek knowledge graph banta hai,
aur query par **Personalized PageRank** chalakar chhupe hue (lexically na mile)
passages bhi mile jaate hain. Ye layer usi design ka stdlib-only, offline,
deterministic house port hai — PyTorch, API key, model weights, network sab nahi.

## Clean integration style

- **File:** `brain/hipporag_layer.py` (`1.0.0-oktimas-port`)
- **Registry tool:** `hipporag` (`brain/tool_registry.py`)
- **Command route:** `hipporag ...` / `hippo ...` (`brain/master_brain.py`)
- **Tests:** `tests/test_hipporag_layer.py` — 32 offline tests
- **Attribution:** `external/hipporag/{LICENSE,ORIGIN.md}`

## Tool

```python
from brain.tool_registry import run_tool

run_tool("hipporag", op="index",
         text='[{"text":"Hassan studies neural networks.","source":"notes"}]')
run_tool("hipporag", op="retrieve", query="neural networks", top_k=5)
run_tool("hipporag", op="qa", query="memory", top_k=3)
run_tool("hipporag", op="entities", top_k=10)
run_tool("hipporag", op="graph", top_k=10)
run_tool("hipporag", op="verify")
```

`op`: `check | stats | index | retrieve | qa | entities | triples | graph |
delete | reset | audit | verify | demo`. Delete/reset **dry-run** hote hain;
`confirm="yes"` ke bina kuch nahi mit'ta.

Command line/master-brain se:

```
hipporag index Hassan studies HippoRAG --source=notes
hipporag retrieve neural networks 5
hipporag qa memory 3
hipporag graph
hipporag delete p00000001 confirm=yes
hipporag verify
```

## State aur safety

- State: `brain/data/hipporag_state.json` (override `OKTIMAS_HIPPORAG_STATE`)
- Audit: `brain/data/hipporag_audit.jsonl` (override `OKTIMAS_HIPPORAG_AUDIT`)
- `MANIFEST` extraction/normalization/damping identity state ke andar hota hai.
  Agar config badal gaya aur purana index load ho, to layer **reject** karta hai
  ("re-index into a fresh save_dir") — silently mix nahi karta.
- Har write redacted, hash-chained audit mein jaata hai (`super_guard.AuditLog`).
- `verify()` apne temp state par chalta hai — live index ko chhuuta nahi.

## Reuse / limits

- Tokenization `brain.cognee_memory` se reuse; audit `super_guard` se.
- Koi naya pip dependency nahi. Upstream PyTorch/OpenAI stack vendored nahi.
- OpenIE rule-based hai (LLM nahi) — complex relations upstream se kam accurately
  extract ho sakte hain. Extractive QA = passage sentences, generated prose nahi.
- Cap: 5,000 passages / 20,000 entities / 100,000 triples / 20,000-char passage.

## Verification

`python -m unittest tests.test_hipporag_layer` → 32 tests, offline, temp state.
Baseline (pehle se integrated 4 layers): 246 tests OK.
