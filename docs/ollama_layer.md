# Ollama Layer — docs/ollama_layer.md

**Repo adopted:** ollama/ollama (repo #22 / #37-nayi, Wave 34)
**License:** **MIT License** — LICENSE verbatim in `external/ollama/LICENSE`
**Provenance:** `external/ollama/ORIGIN.md`
**Layer file:** `brain/ollama_layer.py`
**Tests:** `tests/test_ollama_layer.py` — **32/32 OK** (py3.10, offline, deterministic)
**Registry tool:** `ollama` (16 params)
**Route:** `^(ollama)\b` → `handle_ollama_command`

## 1. Kya hai ye layer?

Ollama ek **Go-based** tool hai LLMs ko locally run karne ke liye. Yeh model serving,
Modelfile management, GGUF quantization, aur chat/completions API provide karta hai.
Hamara yeh ek **native Python port** hai — zero external deps (no Go/llama.cpp),
deterministic, offline simulation.

## 2. Supported quantization (GGUF)

| Quantize | Description |
|----------|-------------|
| **q4_k** | 4-bit quantized (default, ~4GB) |
| **q5_k** | 5-bit quantized (~5GB) |
| **q6_k** | 6-bit quantized (~6GB) |
| **q8_0** | 8-bit quantized (~8GB) |
| **f16** | 16-bit float (~13GB) |

## 3. Commands (`ollama ...`)

```
ollama check | version | models
ollama model add <name> <base_model> <quantize> [template] [system]
ollama model show <name> | model list | model remove <name>
ollama chat <model_id> <message> [system]
ollama complete <model_id> <prompt>
ollama serve [port]
ollama report [n] | stats | clean
```

### Examples

```bash
# Layer status
ollama check

# Version
ollama version

# List models
ollama models

# Add a model
ollama model add my-llama llama3 q4_k

# Show model details
ollama model show my-llama

# Remove a model
ollama model remove my-llama

# Chat with model
ollama chat model_1 "hello" "you are helpful"

# Complete text
ollama complete model_1 "def hello():"

# Serve (simulated, no network)
ollama serve 11434

# Stats
ollama stats

# Report (last N models)
ollama report 5

# Clean (confirm-gated)
ollama clean confirm=yes
```

## 4. Registry tool `ollama`

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| op | str | "check" | Simulator ops plus live_status, live_models, live_chat, live_generate |
| name | str | "" | Model name |
| base_model | str | "" | Base model (llama3, mistral, codellama, etc.) |
| quantize | str | "q4_k" | q4_k, q5_k, q6_k, q8_0, f16 |
| template | str | "" | Modelfile template |
| system | str | "" | System prompt |
| temperature | float | 0.7 | Sampling temperature |
| top_p | float | 0.9 | Top-p sampling |
| top_k | int | 40 | Top-k sampling |
| num_ctx | int | 2048 | Context window |
| seed | int | 42 | Random seed |
| model_id | str | "" | Model ID for chat/complete |
| message | str | "" | Chat message |
| prompt | str | "" | Completion prompt |
| port | int | 11434 | Serve port |
| limit | int | 5 | Report limit |
| confirm | str | "" | Clean confirmation: "yes" or "confirm" |
| host | str | http://localhost:11434 | Local Ollama endpoint for `live_*` operations |
| timeout | float | 30.0 | Per-request timeout in seconds (maximum 300) |

## 5. Master brain route

Pattern: `^(ollama)\b` → `handle_ollama_command(text, user_input)`

## 6. Safety / Privacy

- **Sab local:** JSON state file (`ollama_state.json`), koi network nahi
- **Serve:** simulated only, koi network binding nahi
- **Audit:** redacted audit rows via super_guard `AuditLog`
- **Clean confirm-gated:** `ollama clean` needs `confirm=yes` ya `confirm=confirm`
- **Live calls:** loopback hosts only; errors explicit; no model downloads
- **Legacy simulator:** its operations remain local and report errors as strings

## 7. Testing + proof

- `tests/test_ollama_layer.py` — 32 tests; `tests/test_ollama_integration.py` — 7 tests.
- Current focused run: **39/39 OK** (offline; runtime client mocked).
- Offline + deterministic: tmp state/audit, zero network
- Every command path tested: check, version, models, model_add/show/remove/list, chat, complete, serve, report, stats, clean

## 8. License obligations

- `external/ollama/LICENSE` verbatim (MIT).
- Attribution: OKTIMAS Ollama Layer = ollama/ollama (MIT)
  ke concept ka native Python port. MIT notice preserved.

## 9. Real local-runtime calls

The deterministic layer above remains an offline simulator; it does not start
Ollama or generate model output. For real inference, the `ollama` registry tool
now has separate operations backed by the pinned `ollama` Python client:

```python
from brain.tool_registry import tool_ollama

tool_ollama(op="live_status")
tool_ollama(op="live_models")
tool_ollama(op="live_chat", model_id="qwen3:8b", message="Hello")
tool_ollama(op="live_generate", model_id="qwen3:8b", prompt="Write a greeting")
```

These calls use only loopback HTTP (`localhost`, `127.0.0.1`, or `::1`) and
never pull, delete, or install models. A missing client, unavailable runtime,
invalid response, or unsupported host is reported as an explicit
`OllamaIntegrationError`; it is not replaced with simulated success. Tests use
a mocked client and do not contact a running server.

The local runtime was not running during this integration's environment check,
so live inference is implemented and mock-verified but not yet verified against
an installed Ollama server. No model was downloaded.
