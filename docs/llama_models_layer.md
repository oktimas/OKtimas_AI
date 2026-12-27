# Meta Llama Models adapter

The upstream `meta-llama/llama-models` repository contains the `llama-model`
CLI, model metadata, inference examples, and download tooling. Its root
`LICENSE` points to the README's model-license section; individual Llama
releases have their own Community License and acceptable-use policy. These
terms are not OSI-style open-source licenses. Llama 3.1 and Llama 4 terms, for
example, include model-specific attribution/redistribution requirements and a
700-million-monthly-active-user threshold for additional licensing.

To avoid redistributing or downloading restricted materials, OKTIMAS does not
vendor the upstream package, CLI, source, or weights. It exposes:

- `llama_models_info` / `llama_models(op="licenses")` for the upstream
  model-specific license links.
- `llama_models_chat` / `llama_models(op="chat")` as a local-only bridge to the
  existing Hugging Face runtime for an already-authorized local checkpoint.

Chat requires both a selected `model_version` and
`authorized_adult_confirmed=True`; that flag is an explicit user assertion,
not legal advice or a way to accept terms on anyone else's behalf. A parent,
guardian, or authorized license owner must review and accept the exact model's
license and acceptable-use policy before use. First-time weight loading also
requires `confirm="yes"`. Downloads and remote custom model code are disabled.

The adapter currently supports text chat through Transformers-compatible
tokenizers/models only; it does not install Meta's CLI, download weights,
implement Llama 4 multimodal inference, or independently verify the model's
license/approval status.
