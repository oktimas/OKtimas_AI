# Transformers Layer v1.0 — (repo #19 / #34-nayi)

`brain/transformers_layer.py` — transformer architecture ka native Python port:
[huggingface/transformers](https://github.com/huggingface/transformers)
(**Apache-2.0**; LICENSE verbatim `external/transformers/LICENSE`,
provenance `external/transformers/ORIGIN.md`). Deterministic, **zero external
deps** (no torch/numpy required).

## Kya milta hai

| Block | Kya |
|---|---|
| **Config** | Model config (hidden_size, num_layers, num_heads, vocab_size, max_seq_len, intermediate_size) |
| **Embedding** | Token + position embedding |
| **Multi-head self-attention** | Scaled dot-product attention with causal mask |
| **Feed-forward** | Two-layer MLP with GELU activation |
| **Layer norm** | Layer normalization |
| **Transformer block** | Attention + FF + residual + norm |
| **Transformer model** | Stacked blocks + embedding + final norm |
| **Classification head** | Pooled output → linear → class logits |
| **LM head** | Token logits over vocab |
| **Tokenizer** | Simple word-level (word_to_id / id_to_word) |
| **Metrics** | accuracy_score, f1_score, perplexity |
| **Audit** | Redacted audit rows (super_guard reuse) |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_TRANSFORMERS_AUDIT_LOG`).
- **Koi external dependency nahi** — pure Python, zero network, no torch.
- `clean` confirm-gated; configs/models/runs pruned on clean.

## Commands (`transformers ...` / `hf ...`)

| Command | Kya |
|---|---|
| `transformers check` / `version` | status / v1.0.0 |
| `transformers models` | available model list |
| `transformers configs` | registered configs list |
| `transformers config add <name> <hidden_size> <num_layers> <num_heads> <vocab_size> [intermediate_size] [max_seq_len]` | add model config |
| `transformers config show <name>` / `config remove <name>` | config management |
| `transformers fit <model_name> <config_name> <X_json> <y_json>` | model forward pass |
| `transformers predict <model_id> <X_json>` | predict class labels |
| `transformers score <model_id> <X_json> <y_json> [metric]` | evaluate |
| `transformers tokenize <text>` | tokenize text |
| `transformers detokenize <ids_json>` | detokenize IDs |
| `transformers report [n]` / `stats` | last models / aggregate JSON |
| `transformers clean` | DRY-RUN par phir `confirm=yes` |

## Agent integration

```python
from brain.transformers_layer import fit_model, predict_model, score_model

configs = {'bert-base': ModelConfig('bert-base', hidden_size=768, num_layers=12, num_heads=12, vocab_size=30522)}
res = fit_model("bert_classifier", "bert-base", "[[1,2,3],[4,5,6]]", "[0,1]", configs)
print(res)  # {"id": "model_1", "name": "bert_classifier", ...}
```

## Tests + proof

- `tests/test_transformers_layer.py` — **40/40 OK** (2026-11-15, py3.10).
- Registry tool `transformers` (12 params) — wired; master_brain route
  `^(transformers\|hf)\b`.
- Demo: config add, fit classifier, score accuracy, tokenize — all work.
- Docs: `docs/transformers_layer.md`.

## License obligations

- `external/transformers/LICENSE` verbatim (Apache-2.0).
- Attribution: OKTIMAS Transformers Layer = huggingface/transformers
  (Apache-2.0) ke concept ka native Python port. Apache notice preserved.
