# PEFT Layer v1.0 — (repo #20 / #35-nayi)

`brain/peft_layer.py` — parameter-efficient fine-tuning ka native Python port:
[huggingface/peft](https://github.com/huggingface/peft)
(**Apache-2.0**; LICENSE verbatim `external/peft/LICENSE`,
provenance `external/peft/ORIGIN.md`). Deterministic, **zero external
deps** (no torch/transformers required).

## Kya milta hai

| Block | Kya |
|---|---|
| **LoRA** — Low-Rank Adaptation | W = W0 + ΔW, ΔW = A @ B (trainable low-rank matrices) |
| **IA3** — Inferred Adapter Scaling | Learned vector scaling of activations |
| **Prefix Tuning** | Prepended trainable prefix vectors to keys/values |
| **Adapter Registry** | register_adapter(name, type, target_modules, rank, alpha, dropout, prefix_length) |
| **Forward Pass** — adapter forward pass on input matrix |
| **Score/Eval** — accuracy, f1 metrics on adapter output |
| **Feature Importance** — trainable parameter count per adapter |
| **Audit** — redacted audit rows (super_guard reuse) |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_PEFT_AUDIT_LOG`).
- **Koi external dependency nahi** — pure Python, zero network, no torch.
- Adapter weights persisted in JSON state.
- `clean` confirm-gated; adapters/forwards/runs pruned on clean.

## Commands (`peft ...`)

| Command | Kya |
|---|---|
| `peft check` / `version` | status / v1.0.0 |
| `peft adapters` | registered adapter list |
| `peft adapter add <name> <lora\|ia3\|prefix> <target_modules> [rank] [alpha] [dropout] [prefix_length]` | adapter register |
| `peft adapter show <name>` / `adapter remove <name>` | adapter management |
| `peft adapter list` | all registered adapters |
| `peft forward <adapter_id> <X_json> [target]` | adapter forward pass |
| `peft score <adapter_id> <X_json> <y_json> [metric]` | evaluate adapter |
| `peft report [n]` / `stats` | last adapters / aggregate JSON |
| `peft clean` | DRY-RUN par phir `confirm=yes` |

## Agent integration

```python
from brain.peft_layer import fit_adapter, forward_adapter, score_adapter

configs = {'bert-base': AdapterConfig('bert-base', hidden_size=768, num_layers=12, num_heads=12, vocab_size=30522)}
res = fit_adapter("my-lora", "lora", ["q_proj", "v_proj"], rank=8, alpha=16.0)
print(res)  # {"id": "adapter_1", "name": "test-lora", ...}
```

## Tests + proof

- `tests/test_peft_layer.py` — **29/29 OK** (2026-11-15, py3.10).
- Registry tool `peft` (14 params) — wired; master_brain route
  `^(peft\|peft-layer)\b`.
- Demo: adapter add, forward, score — all work.
- Docs: `docs/peft_layer.md`.

## License obligations

- `external/peft/LICENSE` verbatim (Apache-2.0).
- Attribution: OKTIMAS PEFT Layer = huggingface/peft (Apache-2.0)
  ke concept ka native Python port. Apache notice preserved.
