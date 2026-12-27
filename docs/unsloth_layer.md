# Unsloth Layer — docs/unsloth_layer.md

**Repo adopted:** unslothai/unsloth (repo #21 / #36-nayi, Wave 33)
**License:** **Apache-2.0** — LICENSE verbatim in `external/unsloth/LICENSE`
**Provenance:** `external/unsloth/ORIGIN.md`
**Layer file:** `brain/unsloth_layer.py`
**Tests:** `tests/test_unsloth_layer.py` — **30/30 OK** (py3.10, offline, deterministic)
**Registry tool:** `unsloth` (14 params)
**Route:** `^(unsloth)\b` → `handle_unsloth_command`

## 1. Kya hai ye layer?

Unsloth ek **native Python port** hai unslothai/unsloth ka — memory-efficient fine-tuning
large language models ke liye. Yeh pure Python hai, zero external dependencies
(no torch/transformers). Deterministic aur reproducibility ke liye design kiya gaya hai.

## 2. Supported adapters

| Adapter | Description | Params |
|---------|-------------|--------|
| **LoRA** | Low-Rank Adaptation: W = W0 + ΔW, ΔW = A @ B | rank, alpha, dropout |
| **IA3** | Inferred Adapter Scaling: learned vector scaling | rank |
| **Prefix Tuning** | Prepended trainable prefix vectors | prefix_length, rank |
| **QLoRA** | 4-bit quantized low-rank adaptation | rank, alpha, quantize_4bit |

## 3. Commands (`unsloth ...`)

```
unsloth check | version | adapters
unsloth adapter add <name> <lora|ia3|prefix|qlora> <target_modules> <rank> [alpha] [dropout] [prefix_length]
unsloth adapter show <name> | adapter list | adapter remove <name>
unsloth forward <adapter_id> <X_json> [target]
unsloth score <adapter_id> <X_json> <y_json> [metric]
unsloth report [n] | stats | clean
```

### Examples

```bash
# Layer status
unsloth check

# Version
unsloth version

# Available adapters
unsloth adapters

# Add a LoRA adapter
unsloth adapter add my-lora lora q_proj,v_proj 8 16.0 0.1 5

# Show adapter details
unsloth adapter show my-lora

# List all adapters
unsloth adapter list

# Remove an adapter
unsloth adapter remove my-lora

# Forward pass
unsloth forward adapter_1 [[1,2,3],[4,5,6]] q_proj

# Score adapter
unsloth score adapter_1 [[1,2,3],[4,5,6]] [0,1] accuracy

# Stats
unsloth stats

# Report (last N adapters)
unsloth report 5

# Clean (confirm-gated)
unsloth clean confirm=yes
```

## 4. Registry tool `unsloth` (14 params)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| op | str | "check" | Operation: check, version, adapters, adapter_add, adapter_show, adapter_remove, adapter_list, forward, score, report, stats, clean |
| adapter_name | str | "" | Adapter name |
| adapter_type | str | "" | lora, ia3, prefix, qlora |
| target_modules | str | "" | Comma-separated target module names |
| rank | int | 8 | LoRA/IA3/QLoRA rank |
| alpha | float | 16.0 | LoRA scaling factor |
| dropout | float | 0.0 | Dropout rate |
| prefix_length | int | 5 | Prefix tuning length |
| adapter_id | str | "" | Adapter ID for forward/score |
| X_json | str | "" | Input matrix as JSON |
| y_json | str | "" | Target vector as JSON |
| metric | str | "accuracy" | Scoring metric: accuracy, f1 |
| limit | int | 5 | Report limit |
| confirm | str | "" | Clean confirmation: "yes" or "confirm" |

## 5. Master brain route

Pattern: `^(unsloth)\b` → `handle_unsloth_command(text, user_input)`

## 6. Safety / Privacy

- **Sab local:** JSON state file (`unsloth_state.json`), koi network nahi
- **Audit:** redacted audit rows via super_guard `AuditLog`
- **Clean confirm-gated:** `unsloth clean` needs `confirm=yes` ya `confirm=confirm`
- **Tool kabhi raise nahi karta:** sab errors caught, string response mein return

## 7. Testing + proof

- `tests/test_unsloth_layer.py` — **30/30 OK** (py3.10, 2026-11-17)
- Offline + deterministic: tmp state/audit, zero network
- Every command path tested: check, version, adapters, adapter_add/show/remove/list, forward, score, report, stats, clean

## 8. License obligations

- `external/unsloth/LICENSE` verbatim (Apache-2.0).
- Attribution: OKTIMAS Unsloth Layer = unslothai/unsloth (Apache-2.0) ke concept ka
  native Python port. Apache notice preserved.
