# DAHL client — the LLM the agents run on

`brain/dahl_client.py` is a stdlib-only OpenAI-compatible client for DAHL
(https://inference.dahl.global/v1). It powers two things:

1. `Memory(use_llm=True)` in the native Zep layer (`docs/zep_native.md`).
2. The `DAHL` provider inside `brain/universal_llm.py` — registered in
   `brain/key_manager.py` as the head of the healthy chain, so every agent that
   calls `universal_llm.ask()` / `ask_routed()` uses it first.

## Config (`.env`, never committed)

| var | default | meaning |
|---|---|---|
| `DAHL_API_KEY` | — | enables the client; absent = silent fallback |
| `DAHL_BASE_URL` | `https://inference.dahl.global/v1` | API root |
| `DAHL_MODEL` | `deepseek-ai/DeepSeek-V4-Flash-0731` | primary model |
| `DAHL_MODELS` | built-in chain | comma-separated failover chain |

Built-in chain: DeepSeek-V4-Flash → MiniMax-M2.7 → GLM-5.3-Flash.

The client also reads the project `.env` directly with a stdlib parser (no
python-dotenv). A real process variable always wins; the file only fills the
gaps. This is what lets native layers (Zep) call the client directly, without
`key_manager` having loaded the environment first.

## Why that order (live-verified 2026-11-30)

- **DeepSeek-V4-Flash-0731** — clean `content`, hidden reasoning, ~1 s.
- **MiniMax-M2.7** — puts its whole chain-of-thought inside `content` and
  ignores `enable_thinking`, `chat_template_kwargs` and `reasoning.effort`.
  The client strips `think` blocks and treats an unclosed trace as "no answer"
  (a truncated musing must never be returned as an answer), retrying once with
  a 4× token budget.
- **GLM-5.3-Flash** — free tier regularly answers 429 `model_concurrency`; the
  client honours `Retry-After` (capped at 5 s) and retries once before moving
  to the next model.

## Reliability contract

Nothing raises. Missing key → `None`; HTTP error → next model; all models
failed → `None`. Callers (`universal_llm`, Zep) treat `None` as "fall back to
the deterministic path". `client.last_error`, `client.last_status` and
`client.last_model` carry diagnostics for tooling.

## Tool

`dahl` in the tool registry / master brain:

```
dahl                    → status + model chain
dahl models             → live model list from /models
dahl chat <text>        → one completion
```

## Limits

- **No embeddings.** DAHL serves chat completions only, so every native vector
  layer keeps its deterministic signed-hash embedder (injectable).
- **Cost.** Billed per token; the account needs allocated tokens or every call
  returns HTTP 402.
- **Latency.** One HTTP round trip per call, and the free tier queues: measured
  0.6–22 s for the same short extraction. `Memory(use_llm=True)` does one call
  per message, so batch imports are slow by design (~30 s for 2 messages, ~170 s
  for 7).
